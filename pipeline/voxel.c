#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#ifdef __aarch64__
#define ADDED_AS_SCIPY_ROUNDS(sum, a, b) fma(a, b, sum)
#else
#define ADDED_AS_SCIPY_ROUNDS(sum, a, b) ((sum) + (a) * (b))
#endif


void first_axis(int64_t rows, int64_t n, const uint8_t *solid, float *squares) {
    for (int64_t row = 0; row < rows; row++, solid += n, squares += n) {
        float d = INFINITY;
        for (int64_t z = 0; z < n; z++) {
            d = solid[z] ? 0 : d + 1;
            squares[z] = d;
        }
        d = INFINITY;
        for (int64_t z = n; z-- > 0;) {
            d = solid[z] ? 0 : d + 1;
            float best = squares[z] < d ? squares[z] : d;
            squares[z] = best * best;
        }
    }
}

static void nearest(float *line, int n, int64_t stride, int32_t *positions) {
    int32_t *starts = positions + n, *heights = starts + n;
    int count = 0;
    for (int i = 0; i < n; i++) {
        float height = line[i * stride];
        if (!isfinite(height)) continue;
        int h = (int)height, start = 0;
        while (count) {
            int j = positions[count - 1], diff = h - heights[count - 1] + (i - j) * (i + j);
            int span = 2 * (i - j);
            start = diff <= 0 ? 0 : (diff + span - 1) / span;
            if (start > starts[count - 1]) break;
            count--;
        }
        if (!count) start = 0;
        if (start < n) {
            starts[count] = start;
            positions[count] = i;
            heights[count++] = h;
        }
    }
    if (!count) return;
    for (int k = 0; k < count; k++) {
        int p = positions[k], high = heights[k];
        int end = k + 1 < count ? starts[k + 1] : n;
        for (int i = starts[k]; i < end; i++) {
            int d = i - p;
            line[i * stride] = (float)(high + d * d);
        }
    }
}

void next_axis(int64_t n, int64_t cols, int64_t stride, int64_t reach, int64_t block,
            float *squares, float *work, int32_t *buffer) {
    for (int64_t offset = 0; offset < cols; offset += block) {
        int64_t width = cols - offset < block ? cols - offset : block;
        if (reach >= n - 1) {
            int far = 0;
            for (int64_t i = 0; i < n; i += 4) far += squares[i * stride + offset] >= 64;
            if (far > n / 16) {
                for (int64_t k = 0; k < width; k++)
                    nearest(squares + offset + k, (int)n, stride, buffer);
                continue;
            }
        }
        for (int64_t i = 0; i < n; i++) {
            const float *line = squares + i * stride + offset;
            float *target = work + i * block;
            for (int64_t k = 0; k < width; k++) target[k] = line[k];
        }
        for (int64_t i = 0; i < n; i++) {
            float *dest = squares + i * stride + offset;
            float highest = 0;
            for (int64_t k = 0; k < width; k++) highest = dest[k] > highest ? dest[k] : highest;
            for (int64_t step = 1; step <= reach && step * step < highest; step++) {
                float more = (float)(step * step);
                int64_t a = i - step >= 0 ? i - step : i, b = i + step < n ? i + step : i;
                if (a == i && b == i) break;
                const float *left = work + a * block, *right = work + b * block;
                for (int64_t k = 0; k < width; k++) {
                    float best = (left[k] < right[k] ? left[k] : right[k]) + more;
                    dest[k] = dest[k] < best ? dest[k] : best;
                }
                if (step % 8 == 0) {
                    highest = 0;
                    for (int64_t k = 0; k < width; k++) highest = dest[k] > highest ? dest[k] : highest;
                }
            }
        }
    }
}

void surface(const double *points, const int64_t *faces, int64_t from, int64_t to, double spacing, const int64_t *shape,
             uint8_t *out) {
    for (int64_t f = from; f < to; f++) {
        const double *corner[3];
        int outside = 0;
        double longest = 0;
        for (int c = 0; c < 3; c++) corner[c] = points + 3 * faces[3 * f + c];
        for (int k = 0; k < 3; k++) {
            const double a = corner[0][k], b = corner[1][k], c = corner[2][k];
            outside |= fmax(a, fmax(b, c)) < -1 || fmin(a, fmin(b, c)) > (double)shape[k];
        }
        if (outside) continue;
        for (int c = 0; c < 3; c++) {
            const double *a = corner[c], *b = corner[(c + 2) % 3], u = a[0] - b[0], v = a[1] - b[1], w = a[2] - b[2];
            longest = fmax(longest, sqrt(u * u + v * v + w * w));
        }
        const int64_t steps = (int64_t)fmax(ceil(longest / spacing), 1);
        for (int64_t i = 0; i <= steps; i++)
            for (int64_t j = 0; j <= steps - i; j++) {
                const double a = (double)i / (double)steps, b = (double)j / (double)steps;
                const double c = (double)(steps - i - j) / (double)steps;
                int64_t at[3];
                for (int k = 0; k < 3; k++) {
                    double sum = ADDED_AS_SCIPY_ROUNDS(a * corner[0][k], b, corner[1][k]);
                    sum = ADDED_AS_SCIPY_ROUNDS(sum, c, corner[2][k]);
                    at[k] = (int64_t)rint(sum);
                }
                if (at[0] >= 0 && at[0] < shape[0] && at[1] >= 0 && at[1] < shape[1] && at[2] >= 0 && at[2] < shape[2])
                    out[(at[0] * shape[1] + at[1]) * shape[2] + at[2]] = 1;
            }
    }
}

static inline int64_t entered(uint8_t *room, const int64_t at, int64_t *left, const int64_t count) {
    if (room[at]) return count;
    room[at] = 1, left[count] = at;
    return count + 1;
}

void filled(const uint8_t *solid, const int64_t *shape, uint8_t *out, int64_t from, int64_t to) {
    const int64_t deep = shape[0], tall = shape[2], step = shape[1] * tall, wide = tall + 2, size = (deep + 2) * wide;
    uint8_t *room = malloc((size_t)size);
    int64_t *left = malloc(sizeof(int64_t) * (size_t)(size + 1));
    for (int64_t y = from; y < to; y++) {
        int64_t count = 0;
        memset(room, 1, (size_t)size);
        for (int64_t x = 0; x < deep; x++) memcpy(room + (x + 1) * wide + 1, solid + x * step + y * tall, (size_t)tall);
        for (int64_t x = 1; x <= deep; x++) {
            count = entered(room, x * wide + 1, left, count);
            count = entered(room, x * wide + tall, left, count);
        }
        for (int64_t z = 1; z <= tall; z++) {
            count = entered(room, wide + z, left, count);
            count = entered(room, deep * wide + z, left, count);
        }
        while (count) {
            const int64_t at = left[--count];
            count = entered(room, at - wide, left, count);
            count = entered(room, at + wide, left, count);
            count = entered(room, at - 1, left, count);
            count = entered(room, at + 1, left, count);
        }
        for (int64_t x = 0; x < deep; x++) {
            const uint8_t *in = solid + x * step + y * tall, *seen = room + (x + 1) * wide + 1;
            for (int64_t z = 0; z < tall; z++) out[x * step + y * tall + z] = in[z] | !seen[z];
        }
    }
    free(room), free(left);
}

void smoothed(const void *field, int64_t single, const int64_t *steps, int64_t length, int64_t many,
              const int64_t *place, const double *share, int64_t radius, void *out, int64_t from, int64_t to) {
    double *plane = malloc(sizeof(double) * (size_t)(length * many)), *sum = malloc(sizeof(double) * (size_t)many);
    for (int64_t n = from; n < to; n++) {
        for (int64_t i = 0; i < length; i++) {
            const int64_t begin = n * steps[0] + i * steps[1], step = steps[2];
            double *row = plane + i * many;
            if (single)
                for (int64_t k = 0; k < many; k++) row[k] = ((const float *)field)[begin + k * step];
            else
                for (int64_t k = 0; k < many; k++) row[k] = ((const double *)field)[begin + k * step];
        }
        for (int64_t i = 0; i < length; i++) {
            const int64_t begin = n * steps[0] + i * steps[1], step = steps[2];
            const double *own = plane + place[i + radius] * many;
            for (int64_t k = 0; k < many; k++) sum[k] = own[k] * share[radius];
            for (int64_t r = 0; r < radius; r++) {
                const double *a = plane + place[i + r] * many, *b = plane + place[i + 2 * radius - r] * many;
                for (int64_t k = 0; k < many; k++) sum[k] = ADDED_AS_SCIPY_ROUNDS(sum[k], a[k] + b[k], share[r]);
            }
            if (single)
                for (int64_t k = 0; k < many; k++) ((float *)out)[begin + k * step] = (float)sum[k];
            else
                for (int64_t k = 0; k < many; k++) ((double *)out)[begin + k * step] = sum[k];
        }
    }
    free(plane), free(sum);
}
