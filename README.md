# Hospital Utilization Framework

An end-to-end clinical data engineering pipeline and interactive dashboard designed to isolate, track, and visualize hospital readmission velocities, bed-day intensities, and risk stratification among high-utilizing cohorts. 

This framework is built using a **DuckDB** local analytical database engine for rapid SQL-based cohort compilation and is surfaced publicly via a **Tableau Public** embedded control canvas.

**Live Demo:** [View Live Interactive Dashboard](https://mtsen1.github.io/hosp-admit-dashboard/)

The interface tracks three core clinical dimensions:
1. **Executive Scorecard (KPIs):** Monitoring of global 30-day readmission rates and total super-utilizer bed-day consumption metrics.
2. **Operational Velocity Matrix (Cohort Heatmap):** Chronological breakdown of patient decay curves across distinct operational milestones (Day 30, 60, and 90).
3. **Patient Risk Stratification (Scatter Plot):** A dual log-scale density map tracking individual utilization frequency against resource intensity across defined RFM quintiles.

---

### References

1. **MIMIC-IV Database Citation:**
   Johnson, A., Bulgarelli, L., Pollard, T., Gow, B., Moody, B., Horng, S., Celi, L. A., & Mark, R. (2024). MIMIC-IV (version 3.1). PhysioNet. RRID:SCR_007345. https://doi.org/10.13026/kpb9-mt58

2. **Original Publication Citation:**
   Johnson, A.E.W., Bulgarelli, L., Shen, L. et al. MIMIC-IV, a freely accessible electronic health record dataset. Sci Data 10, 1 (2023). https://doi.org/10.1038/s41597-022-01899-x

3. **PhysioNet Platform Citation:**
   Goldberger, A., Amaral, L., Glass, L., Hausdorff, J., Ivanov, P. C., Mark, R., ... & Stanley, H. E. (2000). PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex physiologic signals. Circulation [Online]. 101 (23), pp. e215–e220. RRID:SCR_007345.