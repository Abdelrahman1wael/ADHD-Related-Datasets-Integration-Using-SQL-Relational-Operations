-- ============================================================================
-- SQL JOIN Operations & Unified Analytical Views
-- ============================================================================
-- Demonstrates INNER JOIN, LEFT JOIN, FULL OUTER JOIN (SQLite 3.39+ / UNION
-- emulation), and ANTI JOINs across the three HYPERAKTIV tables keyed by `id`.
-- ============================================================================

DROP VIEW IF EXISTS v_unified_inner;
CREATE VIEW v_unified_inner AS
SELECT
    p.id,
    p.sex,
    p.sex_label,
    p.age,
    p.age_group_label,
    p.adhd,
    p.diagnosis_label,
    p.add_flag,
    p.bipolar,
    p.unipolar,
    p.anxiety,
    p.substance,
    p.other,
    p.wurs,
    p.asrs,
    p.madrs,
    p.hads_a,
    p.hads_d,
    p.mdq_pos,
    p.med,
    p.med_stimulants,
    p.med_antidepr,
    p.med_moodstab,
    p.med_antipsych,
    p.med_anxiety_benzo,
    p.med_sleep,
    p.med_analgesics_opioids,
    p.acc_days,
    p.hrv_hours,
    1 AS in_patient_info,
    1 AS in_cpt_ii,
    1 AS in_activity_features,
    c.assessment_duration,
    c.adhd_confidence_index,
    c.neuro_confidence_index,
    c.old_overall_index,
    c.general_tscore_omissions,
    c.percent_omissions,
    c.general_tscore_commissions,
    c.percent_commissions,
    c.general_tscore_hitrt,
    c.raw_score_hitrt,
    c.general_tscore_hitse,
    c.raw_score_hitse,
    c.general_tscore_varse,
    c.general_tscore_dprime,
    c.raw_score_dprime,
    c.general_tscore_beta,
    c.general_tscore_perseverations,
    c.percent_perseverations,
    c.general_tscore_hitrtblock,
    c.general_tscore_hitseblock,
    c.general_tscore_hitrtisi,
    c.general_tscore_hitseisi,
    f.acc_mean,
    f.acc_median,
    f.acc_standard_deviation,
    f.acc_variance,
    f.acc_minimum,
    f.acc_maximum,
    f.acc_q20,
    f.acc_q80,
    f.acc_skewness,
    f.acc_kurtosis,
    f.acc_mean_abs_change,
    f.acc_abs_energy,
    f.acc_sum_values,
    f.acc_length,
    f.acc_variation_coefficient,
    f.acc_sample_entropy,
    f.acc_approximate_entropy,
    f.acc_cid_ce_norm,
    f.acc_autocorr_lag_1,
    f.acc_autocorr_lag_9,
    f.acc_longest_strike_above_mean,
    f.acc_longest_strike_below_mean,
    f.acc_pct_reoccurring_values,
    f.acc_ratio_unique_to_length
FROM patient_info AS p
INNER JOIN cpt_ii_summary AS c
    ON p.id = c.id
INNER JOIN activity_features AS f
    ON p.id = f.id;

-- LEFT JOIN anchored on patient_info (preserves all 103 clinical patients)
DROP VIEW IF EXISTS v_unified_left;
CREATE VIEW v_unified_left AS
SELECT
    p.id,
    p.sex,
    p.sex_label,
    p.age,
    p.age_group_label,
    p.adhd,
    p.diagnosis_label,
    p.add_flag,
    p.bipolar,
    p.unipolar,
    p.anxiety,
    p.substance,
    p.other,
    p.wurs,
    p.asrs,
    p.madrs,
    p.hads_a,
    p.hads_d,
    p.mdq_pos,
    p.med,
    p.med_stimulants,
    p.med_antidepr,
    p.med_moodstab,
    p.med_antipsych,
    p.med_anxiety_benzo,
    p.med_sleep,
    p.med_analgesics_opioids,
    p.acc_days,
    p.hrv_hours,
    1 AS in_patient_info,
    CASE WHEN c.id IS NOT NULL THEN 1 ELSE 0 END AS in_cpt_ii,
    CASE WHEN f.id IS NOT NULL THEN 1 ELSE 0 END AS in_activity_features,
    c.assessment_duration,
    c.adhd_confidence_index,
    c.neuro_confidence_index,
    c.old_overall_index,
    c.general_tscore_omissions,
    c.percent_omissions,
    c.general_tscore_commissions,
    c.percent_commissions,
    c.general_tscore_hitrt,
    c.raw_score_hitrt,
    c.general_tscore_hitse,
    c.raw_score_hitse,
    c.general_tscore_varse,
    c.general_tscore_dprime,
    c.raw_score_dprime,
    c.general_tscore_beta,
    c.general_tscore_perseverations,
    c.percent_perseverations,
    c.general_tscore_hitrtblock,
    c.general_tscore_hitseblock,
    c.general_tscore_hitrtisi,
    c.general_tscore_hitseisi,
    f.acc_mean,
    f.acc_median,
    f.acc_standard_deviation,
    f.acc_variance,
    f.acc_minimum,
    f.acc_maximum,
    f.acc_q20,
    f.acc_q80,
    f.acc_skewness,
    f.acc_kurtosis,
    f.acc_mean_abs_change,
    f.acc_abs_energy,
    f.acc_sum_values,
    f.acc_length,
    f.acc_variation_coefficient,
    f.acc_sample_entropy,
    f.acc_approximate_entropy,
    f.acc_cid_ce_norm,
    f.acc_autocorr_lag_1,
    f.acc_autocorr_lag_9,
    f.acc_longest_strike_above_mean,
    f.acc_longest_strike_below_mean,
    f.acc_pct_reoccurring_values,
    f.acc_ratio_unique_to_length
FROM patient_info AS p
LEFT JOIN cpt_ii_summary AS c
    ON p.id = c.id
LEFT JOIN activity_features AS f
    ON p.id = f.id;

-- FULL OUTER JOIN emulated portably with CTE + UNION + LEFT JOINs
-- Preserves all 134 unique participant IDs across all three tables
DROP VIEW IF EXISTS v_unified_full;
CREATE VIEW v_unified_full AS
WITH all_ids AS (
    SELECT id FROM patient_info
    UNION
    SELECT id FROM cpt_ii_summary
    UNION
    SELECT id FROM activity_features
)
SELECT
    a.id,
    p.sex,
    p.sex_label,
    p.age,
    p.age_group_label,
    p.adhd,
    p.diagnosis_label,
    p.add_flag,
    p.bipolar,
    p.unipolar,
    p.anxiety,
    p.substance,
    p.other,
    p.wurs,
    p.asrs,
    p.madrs,
    p.hads_a,
    p.hads_d,
    p.mdq_pos,
    p.med,
    p.med_stimulants,
    p.med_antidepr,
    p.med_moodstab,
    p.med_antipsych,
    p.med_anxiety_benzo,
    p.med_sleep,
    p.med_analgesics_opioids,
    p.acc_days,
    p.hrv_hours,
    CASE WHEN p.id IS NOT NULL THEN 1 ELSE 0 END AS in_patient_info,
    CASE WHEN c.id IS NOT NULL THEN 1 ELSE 0 END AS in_cpt_ii,
    CASE WHEN f.id IS NOT NULL THEN 1 ELSE 0 END AS in_activity_features,
    c.assessment_duration,
    c.adhd_confidence_index,
    c.neuro_confidence_index,
    c.old_overall_index,
    c.general_tscore_omissions,
    c.percent_omissions,
    c.general_tscore_commissions,
    c.percent_commissions,
    c.general_tscore_hitrt,
    c.raw_score_hitrt,
    c.general_tscore_hitse,
    c.raw_score_hitse,
    c.general_tscore_varse,
    c.general_tscore_dprime,
    c.raw_score_dprime,
    c.general_tscore_beta,
    c.general_tscore_perseverations,
    c.percent_perseverations,
    c.general_tscore_hitrtblock,
    c.general_tscore_hitseblock,
    c.general_tscore_hitrtisi,
    c.general_tscore_hitseisi,
    f.acc_mean,
    f.acc_median,
    f.acc_standard_deviation,
    f.acc_variance,
    f.acc_minimum,
    f.acc_maximum,
    f.acc_q20,
    f.acc_q80,
    f.acc_skewness,
    f.acc_kurtosis,
    f.acc_mean_abs_change,
    f.acc_abs_energy,
    f.acc_sum_values,
    f.acc_length,
    f.acc_variation_coefficient,
    f.acc_sample_entropy,
    f.acc_approximate_entropy,
    f.acc_cid_ce_norm,
    f.acc_autocorr_lag_1,
    f.acc_autocorr_lag_9,
    f.acc_longest_strike_above_mean,
    f.acc_longest_strike_below_mean,
    f.acc_pct_reoccurring_values,
    f.acc_ratio_unique_to_length
FROM all_ids AS a
LEFT JOIN patient_info AS p
    ON a.id = p.id
LEFT JOIN cpt_ii_summary AS c
    ON a.id = c.id
LEFT JOIN activity_features AS f
    ON a.id = f.id
ORDER BY a.id;

-- ANTI JOIN: orphan activity feature records with no clinical patient record
DROP VIEW IF EXISTS v_orphan_activity_ids;
CREATE VIEW v_orphan_activity_ids AS
SELECT
    f.id,
    f.acc_mean,
    f.acc_standard_deviation,
    f.acc_length
FROM activity_features AS f
LEFT JOIN patient_info AS p
    ON f.id = p.id
WHERE p.id IS NULL
ORDER BY f.id;

-- Modality coverage matrix across all 134 unique IDs
DROP VIEW IF EXISTS v_modality_coverage;
CREATE VIEW v_modality_coverage AS
SELECT
    in_patient_info,
    in_cpt_ii,
    in_activity_features,
    COUNT(*) AS participant_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM v_unified_full), 2) AS pct_of_union
FROM v_unified_full
GROUP BY in_patient_info, in_cpt_ii, in_activity_features
ORDER BY participant_count DESC;
