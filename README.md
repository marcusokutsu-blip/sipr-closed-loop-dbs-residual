# SIPR Closed-Loop DBS Residual Controller

Constitutive software-only residual layer for closed-loop neuromodulation / adaptive deep-brain stimulation.

Builds on published biomarkers as residual sources. Not a clinical claim. Hardware unchanged. No fifth face.

## Source studies

- Scangos et al., *Nature Medicine* 2021 — personalized gamma residual for treatment-resistant depression  
  https://doi.org/10.1038/s41591-021-01480-w
- Reimer et al., *Science Translational Medicine* 2024 — striatal stimulation and evidence-accumulation residual  
  https://www.science.org/doi/10.1126/scitranslmed.adp1723
- Stanslaski et al., *npj Parkinson's Disease* 2024 — ADAPT-PD sensing methodology (beta residual)  
  https://doi.org/10.1038/s41531-024-00772-5
- UCLA / Tel Aviv closed-loop sleep stimulation for memory consolidation  
  https://www.uclahealth.org/news/release/deep-brain-stimulation-during-sleep-strengthens-memory

## Quick start

```bash
python sipr_dbs_residual_controller.py
```

## Formal note

See `SIPR_ClosedLoop_DBS_Residual_Formal.md` for the full constitutive write-up, residual arithmetic, demo descriptions, and limitations.

## License

Constitutive research artifact. Use and extend freely; cite the source studies when referencing their biomarkers.
