"""Point the report source at the recreated figures and renumber figures by order of appearance (2026-11-24).

Run once (repository root): python -I -B reports/figure_recreation/scripts/update_report_figures.py
Edits reports/project_report_20261124/_source/REPORT_SOURCE.md only (backup in _backup_pre_figure_recreation_20261124/).
Text, tables and numbers are unchanged except: image paths, figure numbers (sequential by appearance), the list of
figures, and two caption corrections (Figure 4 scope; Figure 17 marker legend).
"""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
P = REPO / "reports" / "project_report_20261124" / "_source" / "REPORT_SOURCE.md"
s = P.read_text(encoding="utf-8")

PATHS = {
    "figures/fig01_dataset_construction_flow.png": "figures/figure_01_dataset_construction_flow.png",
    "figures/fig02a_v1_SFD_distributions.png": "figures/figure_02_v1_label_distributions.png",
    "figures/fig02b_v1_SFD_by_event.png": "figures/figure_03_v1_labels_by_event.png",
    "figures/fig03_v1_syndication_by_event.png": "figures/figure_04_v1_records_vs_content_clusters.png",
    "figures/fig13_v2_source_volume.png": "figures/figure_05_discovery_volume_by_source.png",
    "figures/fig14_v2_retrieval_funnel.png": "figures/figure_06_v2_retrieval_and_archive_fallback.png",
    "figures/fig15_v2_interim_discovery.png": "figures/figure_07_v2_interim_discovery_and_outlets.png",
    "figures/fig16_v2_interim_syndication_signal.png": "figures/figure_08_v2_repeated_headline_share.png",
    "figures/fig04_v1_human_agreement_forest.png": "figures/figure_09_human_agreement_pilot_vs_calibration.png",
    "figures/fig05_v1_event_effects_dedup.png": "figures/figure_10_v1_event_effects_syndication_control.png",
    "figures/fig06_v1_abs_performance.png": "figures/figure_11_abs_cross_validated_vs_held_out.png",
    "figures/fig07_v1_abs_predicted_vs_label.png": "figures/figure_12_abs_predicted_vs_label_distributions.png",
    "figures/fig08_v1_abs_ablation.png": "figures/figure_13_abs_input_ablation.png",
    "figures/fig09_v1_rs_feature_distributions.png": "figures/figure_14_rs_feature_distributions.png",
    "figures/fig10_v1_rs_correlation_heatmap.png": "figures/figure_15_rs_feature_correlations.png",
    "figures/fig11_v1_rs_event_effects.png": "figures/figure_16_rs_event_effects_syndication_control.png",
    "figures/fig12_v1_abs_rs_associations.png": "figures/figure_17_abs_x_rs_associations.png",
}
for old, new in PATHS.items():
    assert s.count(old) == 1, old
    s = s.replace(old, new)

# one-pass renumbering (old -> new); numbers not listed are unchanged
RENUM = {5: 9, 6: 10, 7: 5, 8: 6, 9: 7, 10: 8}
s, n_ren = re.subn(r"\bFigure (\d+)\b", lambda m: f"Figure {RENUM.get(int(m.group(1)), int(m.group(1)))}", s)

# caption corrections (genuine errors / new marker)
old4 = "![Figure 4. V1 eligible records vs unique content clusters per event (n = 733 records).]"
new4 = ("![Figure 4. V1 eligible records vs unique content clusters, for the six events used in the comparative "
        "analyses (cluster counts are not available for E003, E007 and E010).]")
assert s.count(old4) == 1
s = s.replace(old4, new4)
old17 = "![Figure 17. ABS outputs × RS features: Spearman correlations (n = 544 input groups; 66 pairs).]"
new17 = ("![Figure 17. ABS outputs × RS features: Spearman correlations (n = 544 input groups; 66 pairs). "
         "• marks the 17 associations that are stable across cluster-level and short-text variants.]")
assert s.count(old17) == 1
s = s.replace(old17, new17)

# list of figures in order of appearance
lof_old = re.search(r"## List of figures\n\n\| No\. \| Title \|\n\|---\|---\|\n(?:\|.*\|\n)+", s).group(0)
titles = ["Dataset construction flow, V1 and V2", "V1 S/F/D label distributions", "V1 S/F/D labels by event",
          "V1 eligible records vs unique content clusters (six comparison events)",
          "Discovery volume per event: V1 vs GDELT vs Media Cloud", "V2 text acquisition and archive fallback (feasibility sample)",
          "V2 interim discovery and outlet diversity", "V2 repeated-headline (syndication) signal",
          "Human agreement: pilot vs calibration round 1", "V1 event effect sizes with and without syndicated duplicates",
          "ABS component performance: cross-validated vs leave-one-event-out", "ABS predicted vs label category distributions",
          "ABS input ablation", "RS feature distributions", "RS feature correlation matrix",
          "RS feature event effects with and without duplicates", "ABS outputs × RS features"]
lof_new = "## List of figures\n\n| No. | Title |\n|---|---|\n" + "".join(f"| {i} | {t} |\n" for i, t in enumerate(titles, 1))
s = s.replace(lof_old, lof_new)

# check: captions now numbered 1..17 in order of appearance
caps = [int(x) for x in re.findall(r"!\[Figure (\d+)\.", s)]
assert caps == list(range(1, 18)), caps
P.write_text(s, encoding="utf-8")
print("paths replaced:", len(PATHS), "| 'Figure N' tokens processed:", n_ren, "| caption order:", caps)
