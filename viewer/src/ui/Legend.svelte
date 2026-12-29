<script lang="ts">
  import { ROLES, atWorkRamp } from "../engine/roles";
  import { t } from "../i18n";
  import { plainName } from "../selection";
  import type { Viewer } from "../state.svelte";

  // how to read the colours of the switches In use and Stretched: each colour from none (light, or the grey of a muscle at
  // rest) to full (dark)
  let { viewer }: { viewer: Viewer } = $props();
  const ACTIVATION = ROLES.filter((role) => role !== "stretched");
  const lang = $derived(viewer.lang);
  const use = $derived(viewer.useShown ? viewer.figure.use : null);
  const roles = $derived(ACTIVATION.filter((role) => use?.[role]));
  const atWork = $derived(viewer.figure.atWork);
  // in use without a colour on the surface
  const beneath = $derived(viewer.useShown && viewer.mode === "normal" ? viewer.figure.beneath : []);
  const names = $derived([...new Set(beneath.map((s) => plainName(s, lang)))].join(", "));
</script>

{#if viewer.useShown || viewer.stretchShown}
  <div class="legend float" role="group" aria-label={t(lang, "legend")}>
    {#if viewer.useShown && !roles.length}
      <p class="none">{t(lang, use ? "noWork" : "noUse")}</p>
    {/if}
    {#each roles as role (role)}
      <span class="ramp {role}" style:background={atWork ? atWorkRamp(role) : null} aria-hidden="true"></span>
      <span>{t(lang, role)}</span>
    {/each}
    {#if roles.length && atWork}
      <p class="ends">{t(lang, "atWork")}</p>
    {/if}
    {#if viewer.stretchShown}
      <span class="ramp stretched" aria-hidden="true"></span><span>{t(lang, "stretched")}</span>
    {/if}
    {#if viewer.stretchShown || (roles.length && !atWork)}
      <p class="ends">
        {t(lang, !viewer.stretchShown ? "lightDark" : roles.length && !atWork ? "lightDarkBoth" : "lightDarkFar")}
      </p>
    {/if}
    {#if names}
      <p class="ends">
        {t(lang, "beneath", { names })}
        {#if !viewer.solidOnly}
          <button class="link" onclick={() => viewer.setDeepShown(!viewer.deepShown)}>
            {t(lang, viewer.deepShown ? "hideIt" : "showBeneath")}
          </button>
        {/if}
      </p>
    {/if}
  </div>
{/if}
