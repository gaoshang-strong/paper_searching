# Paper Summaries

## 1. One Size Fits All? Comparing Foundation and Task-specific Models for Retinal Fluid Segmentation.

**Journal:** medRxiv : the preprint server for health sciences  
**Year:** 2026  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/42094155/](https://pubmed.ncbi.nlm.nih.gov/42094155/)  

**Goal:** To compare the performance of a task-specific segmentation model (RetiFluidNet) and an ophthalmic foundation model (VisionFM) for automated retinal fluid segmentation in OCT images.

**Data:** A standard benchmarking dataset containing 4,248 OCT images from 48 patients with three retinal diseases (diabetic macular edema and age-related macular degeneration) was used.

**Main Finding:** The task-specific model (RetiFluidNet) achieved higher segmentation performance and more consistent fluid quantification across devices compared to the foundation model (VisionFM). These results indicate that specialized task-specific models remain more reliable than general-purpose foundation models for retinal fluid segmentation, emphasizing the need for targeted adaptation before clinical deployment.

---

## 2. A three-dimensional multi-modal foundation model for optical coherence tomography.

**Journal:** Nature biomedical engineering  
**Year:** 2026  
**Impact Factor (2yr):** 12.002016129032258  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/42032038/](https://pubmed.ncbi.nlm.nih.gov/42032038/)  

**Goal:** To develop a three-dimensional multi-modal foundation model for optical coherence tomography that integrates 3D OCT with other retinal imaging modalities for improved diagnostic and prognostic tasks.

**Data:** The study uses 26,605 3D OCT volumes (1.62 million 2D slices) for pre-training, 26,685 pairs of OCT and infrared retinal images, and over 4 million 2D OCT slices with 400 thousand en face retinal images from 6 multi-centre clinical trials across 23 countries.

**Main Finding:** The OCTCube-M framework, including uni-modal OCTCube, bi-modal OCTCube-IR, and tri-modal OCTCube-EF models, achieved state-of-the-art performance in predicting 8 retinal diseases and robust generalizability across cohorts, devices, and modalities. OCTCube-EF excelled in predicting geographic atrophy growth rate, demonstrating substantial utility in clinical trials and cross-site, cross-device, cross-modality, and systemic disease prediction.

---

## 3. A predictive atlas of disease onset from retinal fundus photographs: a modelling study using data from population-based cohorts.

**Journal:** The Lancet. Digital health  
**Year:** 2026  
**Impact Factor (2yr):** 13.64951768488746  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41856874/](https://pubmed.ncbi.nlm.nih.gov/41856874/)  

**Goal:** To systematically assess the extent to which retinal fundus photographs can predict incident disease onset across the human phenome, and to benchmark their added value beyond readily available patient characteristics.

**Data:** Data from 61,256 individuals in the UK Biobank cohort with retinal images collected at baseline (2009-2010) and linked to hospital and death records, with external validation in 7,248 individuals from the EPIC-Norfolk Eye Study.

**Main Finding:** Retinal fundus photographs improved discriminative performance for 306 of 752 disease endpoints, including 280 outside ophthalmology, but did not improve prediction for cardiovascular diseases compared to established scores. Predictive improvements were linked to retinal vascularisation patterns and genetic findings, including a low-frequency missense variant in IMPA1 associated with decreased risk across 48 diseases.

---

## 4. Time and person sensitive foundation model for disease prediction and risk stratification.

**Journal:** NPJ digital medicine  
**Year:** 2026  
**Impact Factor (2yr):** 11.26997084548105  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41832356/](https://pubmed.ncbi.nlm.nih.gov/41832356/)  

**Goal:** To develop a foundation model for retinal fundus photographs that incorporates temporal modeling to improve disease prediction and risk stratification, particularly for systemic diseases.

**Data:** The model, RETFound Plus, was trained on 1,304,292 fundus photographs from 304,345 participants across multiple visits, and validated on external multi-regional, multi-ethnic datasets from the UK, US, Singapore, Hong Kong, and Denmark.

**Main Finding:** RETFound Plus improved calibration and 5-year risk prediction for both systemic and ocular diseases compared to RETFound, with larger gains for systemic outcomes (stroke, myocardial infarction, diabetes, hypertension; +4-10% c-index) than ocular outcomes (diabetic retinopathy, glaucoma; +3-7% c-index). It also enhanced risk stratification for systemic diseases, showing 1.2-2.1-fold higher hazard-ratio trends, with consistent results across diverse external datasets.

---

## 5. Association between retinal AV ratio and coronary artery disease severity in acute coronary syndrome and chronic coronary syndrome Patients: A prospective study.

**Journal:** Indian heart journal  
**Year:** 2026  
**Impact Factor (2yr):** 0.6321381142098274  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41548693/](https://pubmed.ncbi.nlm.nih.gov/41548693/)  

**Goal:** To evaluate the correlation between retinal arteriovenous (AV) ratio and coronary artery disease severity, as assessed by SYNTAX score, in patients with acute coronary syndrome (ACS) and chronic coronary syndrome (CCS) using AI-based retinal image analysis.

**Data:** A prospective study of 332 participants (110 with ACS, 120 with CCS, and 102 angiographically normal controls) using retinal fundus imaging analyzed by AI models (VC-Net and SegFormer) and coronary angiography with SYNTAX score calculation.

**Main Finding:** In CCS patients, a significant inverse correlation was found between retinal AV ratio and SYNTAX score (r = -0.344; p < 0.001), which persisted after adjustment. An AI model accurately classified patients into SYNTAX risk categories with 94.1% accuracy, suggesting that retinal AV ratio can serve as a non-invasive surrogate marker for coronary artery disease severity in CCS patients.

---

## 6. A systematic review of vision and vision-language foundation models in ophthalmology.

**Journal:** Advances in ophthalmology practice and research  
**Year:** 2026  
**Impact Factor (2yr):** 3.365079365079365  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41532028/](https://pubmed.ncbi.nlm.nih.gov/41532028/)  

**Goal:** To systematically review the current evidence on the use of vision and vision-language foundation models in ophthalmology, identifying key applications, outcomes, and challenges.

**Data:** A comprehensive search of PubMed, Web of Science, Scopus, and Google Scholar for studies published between January 2020 and July 2025, yielding 10 studies covering retinal diseases, glaucoma, and ocular surface tumors.

**Main Finding:** Foundation models achieved high diagnostic accuracy, up to 95% for retinal diseases and comparable performance for glaucoma detection, often matching or exceeding experienced clinicians. However, challenges such as algorithmic bias, overfitting, high computational demands, and interpretability issues hinder clinical adoption. Future work should focus on improving model generalizability, transparency, and integration into routine practice.

---

## 7. Multimodal artificial intelligence in retinal vascular and neovascular macular diseases: a systematic review of diagnostic and prognostic applications.

**Journal:** BMC ophthalmology  
**Year:** 2025  
**Impact Factor (2yr):** 1.78263585259213  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41444944/](https://pubmed.ncbi.nlm.nih.gov/41444944/)  

**Goal:** To systematically review the diagnostic and prognostic applications of multimodal artificial intelligence in retinal vascular diseases, including diabetic retinopathy, retinal vein occlusion, and neovascular age-related macular degeneration.

**Data:** Six databases (PubMed, Embase, Scopus, Web of Science, IEEE Xplore, and Cochrane Library) were searched for English-language studies published between 1 January 2019 and 1 November 2025. Eligible studies applied AI or machine learning models integrating two or more data modalities, such as OCT, fundus imaging, and clinical information.

**Main Finding:** Multimodal AI systems consistently outperformed unimodal models and, in several cases, exceeded expert ophthalmologist performance, with diagnostic accuracy for AMD and PCV ranging from 87% to 96% and AUC values up to 0.989. Prognostic models for treatment response or recurrence in nAMD and RVO achieved AUCs between 0.972 and 0.980. However, most studies were retrospective, single-center, and had moderate-to-high risk of bias, highlighting the need for larger, prospective, multicenter validation.

---

## 8. Multimodal Deep Learning for Stroke Prediction and Detection using Retinal Imaging and Clinical Data.

**Journal:** Annual International Conference of the IEEE Engineering in Medicine and Biology Society. IEEE Engineering in Medicine and Biology Society. Annual International Conference  
**Year:** 2025  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41337209/](https://pubmed.ncbi.nlm.nih.gov/41337209/)  

**Goal:** To explore the impact of leveraging retinal images and clinical data for stroke detection and risk prediction using a multimodal deep neural network.

**Data:** Optical Coherence Tomography (OCT) and infrared reflectance retinal scans combined with clinical data (demographics, vital signs, diagnosis codes) from a real-world dataset of 37,000 scans, with a smaller labeled subset for fine-tuning and evaluation.

**Main Finding:** The proposed multimodal deep learning framework achieved a 5% AUROC improvement over unimodal image-only baselines and an 8% improvement over an existing state-of-the-art foundation model. The results demonstrate the predictive ability of retinal imaging and clinical data in detecting lasting retinal effects associated with acute stroke and forecasting future stroke risk, highlighting the potential for non-invasive, cost-effective stroke risk assessment.

---

## 9. REECAP: Contrastive learning of retinal aging reveals genetic loci linking morphology to eye disease.

**Journal:** medRxiv : the preprint server for health sciences  
**Year:** 2025  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41332846/](https://pubmed.ncbi.nlm.nih.gov/41332846/)  

**Goal:** To develop and validate a contrastive learning framework that leverages chronological age to align retinal image representations along the aging axis, enabling the discovery of genetic loci associated with age-related eye diseases.

**Data:** The study uses 87,478 fundus images from 52,742 UK Biobank participants, fine-tuning the RETFound retinal foundation model with a contrastive objective guided by chronological age.

**Main Finding:** GWAS of REECAP embeddings identifies 178 loci, including 27 that colocalize with risk loci of age-related eye diseases, 14 of which were undetected by conventional disease-label GWAS. REECAP also enables conditional image synthesis linking genetic variation to interpretable anatomical changes, and benchmarking shows it enhances both locus discovery and disease relevance of genetic associations.

---

## 10. Oculomics meets exposomics: a roadmap for applying multi-modal ocular biomarkers in precision environmental health research.

**Journal:** Exposome  
**Year:** 2025  
**Impact Factor (2yr):** 4.421052631578948  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41281807/](https://pubmed.ncbi.nlm.nih.gov/41281807/)  

**Goal:** To propose a roadmap for integrating multi-modal ocular biomarkers with exposomics to advance precision environmental health by linking environmental exposures to systemic health outcomes.

**Data:** The paper reviews evidence from retinal imaging modalities (color fundus photography, optical coherence tomography, optical coherence tomography angiography) and ocular fluids (tears, aqueous humor, vitreous humor) as sources of biomarkers.

**Main Finding:** Ocular biomarkers can non-invasively capture environmental exposures and predict systemic conditions like cardiovascular and neurodegenerative diseases. Future research should leverage exposome-wide association studies, high-dimensional mediation analysis, and multi-modal foundation models, though challenges in standardization, validation, and ethics remain. Advances in AI and global consortia are critical to realizing the potential of oculomics in precision environmental health.

---

## 11. Performance of General-Purpose Vision Language Models and Ophthalmology Foundation Models in Glaucoma Detection and Function Prediction.

**Journal:** Translational vision science & technology  
**Year:** 2025  
**Impact Factor (2yr):** 2.4758155230596177  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41258693/](https://pubmed.ncbi.nlm.nih.gov/41258693/)  

**Goal:** To evaluate the performance of vision-language models (VLMs) in glaucoma detection and visual field mean deviation (VF MD) prediction using optical coherence tomography (OCT) images.

**Data:** A total of 27,610 SPECTRALIS OCT images from 1025 participants (1690 eyes) from the Diagnostic Innovations in Glaucoma Study (DIGS) and the African Descent and Glaucoma Evaluation Study (ADAGES) were used.

**Main Finding:** The fine-tuned LLaVA model achieved the best performance with an AUC of 0.92 for glaucoma classification and an MAE of 1.79 dB for VF MD prediction. RETFound and PaliGemma also performed well, with AUCs of 0.91 and 0.90 and MAEs of 1.87 dB and 1.84 dB, respectively. Fine-tuned VLMs matched or exceeded specialized foundation models and traditional CNN-based methods, demonstrating their potential for scalable glaucoma care.

---

## 12. Can a Natural Image-Based Foundation Model Outperform a Retina-Specific Model in Detecting Ocular and Systemic Diseases?

**Journal:** Ophthalmology science  
**Year:** 2025  
**Impact Factor (2yr):** 3.104441776710684  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41140901/](https://pubmed.ncbi.nlm.nih.gov/41140901/)  

**Goal:** To compare the performance of DINOv2, a natural image-based foundation model, against RETFound, a retina-specific foundation model, in detecting ocular and systemic diseases.

**Data:** Eight open-source datasets (APTOS-2019, IDRID, MESSIDOR2, PAPILA, Glaucoma Fundus, JSIEC, Retina, OCTID) for ocular diseases and the Moorfields AlzEye dataset and UK Biobank for systemic diseases were used for fine-tuning and testing.

**Main Finding:** DINOv2 generally outperformed RETFound in ocular disease detection tasks, while RETFound showed superior performance in predicting systemic disease incidence. These results highlight that general-purpose and domain-specific foundation models excel in different clinical scenarios, emphasizing the need to align model selection with task requirements.

---

## 13. Optimizing retinal images based carotid atherosclerosis prediction with explainable foundation models.

**Journal:** NPJ digital medicine  
**Year:** 2025  
**Impact Factor (2yr):** 11.26997084548105  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/41028180/](https://pubmed.ncbi.nlm.nih.gov/41028180/)  

**Goal:** To determine the optimal selection and fine-tuning strategies for foundation models in classifying carotid atherosclerosis from retinal images.

**Data:** Retinal images from 39,620 individuals were used, along with four vision foundation models and three fine-tuning methods.

**Main Finding:** DINOv2 with low-rank adaptation achieved the best performance (AUC=0.71, sensitivity=0.87, specificity=0.44), prognostic relevance (hazard ratio=2.20), and vascular alignment. These results support the feasibility of opportunistic atherosclerosis and CVD screening using retinal imaging, though further external validation is needed.

---

## 14. Association between gamma-glutamyl transferase levels and the retinal age gap.

**Journal:** Frontiers in physiology  
**Year:** 2025  
**Impact Factor (2yr):** 3.2926475914523725  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/40933305/](https://pubmed.ncbi.nlm.nih.gov/40933305/)  

**Goal:** To develop a retinal age prediction model based on a foundation model using fundus images and to determine the association between gamma-glutamyl transferase (GGT) levels and the retinal age gap.

**Data:** A total of 36,044 fundus images from 9,752 participants in the Jidong Eye Cohort Study were used, with 8,869 images from 3,010 healthy individuals for model training and validation, and 4,081 images from 4,081 participants with available GGT data for association analysis.

**Main Finding:** The trained model achieved excellent performance with a mean absolute error of 2.42 ± 0.08 years. Increased GGT levels were significantly associated with accelerated retinal aging, as shown by positive trends in retinal age gap across GGT quartiles in fully adjusted models. These findings suggest that elevated GGT levels may have an adverse effect on the aging process.

---

## 15. Artificial intelligence oculomics for systemic health and longevity medicine: 2025 and beyond.

**Journal:** Current opinion in ophthalmology  
**Year:** 2025  
**Impact Factor (2yr):** 2.893617021276596  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/40910901/](https://pubmed.ncbi.nlm.nih.gov/40910901/)  

**Goal:** To summarize recent advances in oculomics and assess the opportunities, challenges, and future directions of using artificial intelligence applied to retinal imaging for systemic health monitoring and longevity medicine.

**Data:** Retinal imaging modalities including color fundus photography, optical coherence tomography (OCT), OCT angiography (OCTA), and wide-field imaging, integrated with deep learning algorithms, are used to detect and manage systemic diseases.

**Main Finding:** Artificial intelligence applied to retinal imaging has matured from proof-of-concept classifiers to externally validated, occasionally regulated tools that noninvasively profile systemic conditions. Multiplexed foundation models and multimodal transformers herald a shift toward holistic oculomics platforms, but prospective multicenter trials, equitable performance auditing, and health-economic evaluations are essential before widescale clinical adoption.

---

## 16. A Novel Foundation Model-Based Framework for Multimodal Retinal Age Prediction.

**Journal:** IEEE journal of translational engineering in health and medicine  
**Year:** 2025  
**Impact Factor (2yr):** 3.0  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/40740833/](https://pubmed.ncbi.nlm.nih.gov/40740833/)  

**Goal:** To develop a novel foundation model-based framework for multimodal retinal age prediction by fusing color fundus photography and optical coherence tomography data, and to evaluate its performance in predicting retinal age and classifying non-ocular diseases.

**Data:** Retinal images (color fundus photography and optical coherence tomography) from over 80,000 participants in the UK Biobank were used for training and evaluation.

**Main Finding:** The multimodal model achieved a mean absolute error of 2.75 years in retinal age prediction, outperforming traditional CNN and single-modality approaches. Multimodal retinal age gap values also showed superior performance in classifying diabetes mellitus type 1, multiple sclerosis, and chronic kidney disease, highlighting the clinical relevance of multimodal fusion for non-ocular disease detection.

---

## 17. Independent Evaluation of RETFound Foundation Model's Performance on Optic Nerve Analysis Using Fundus Photography.

**Journal:** Ophthalmology science  
**Year:** 2025  
**Impact Factor (2yr):** 3.104441776710684  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/40161459/](https://pubmed.ncbi.nlm.nih.gov/40161459/)  

**Goal:** To evaluate RETFound, a retinal image foundation model, as a feature extractor for predicting optic nerve metrics such as cup-to-disc ratio (CDR) and retinal nerve fiber layer (RNFL) thickness using an independent clinical dataset.

**Data:** Fundus photography and RNFL OCT data from 463 patients (776 image pairs) at the Byers Eye Institute, Stanford University, with study dates within 6 months of each other.

**Main Finding:** RETFound-based models accurately predicted CDR and average RNFL thickness from fundus photos, outperforming baseline models using VGG16 and Vision Transformers. Despite not being trained for these specific tasks, RETFound effectively overcame small dataset limitations and demonstrated strong performance in specialized optic nerve evaluation.

---

## 18. HyMNet: A Multimodal Deep Learning System for Hypertension Prediction Using Fundus Images and Cardiometabolic Risk Factors.

**Journal:** Bioengineering (Basel, Switzerland)  
**Year:** 2024  
**Impact Factor (2yr):** 3.069802731411229  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/39593740/](https://pubmed.ncbi.nlm.nih.gov/39593740/)  

**Goal:** To develop a multimodal deep learning system called HyMNet that integrates fundus images and cardiometabolic risk factors (age and sex) to enhance hypertension detection.

**Data:** The system was trained on 5016 retinal images from 1243 individuals provided by the Saudi Ministry of National Guard Health Affairs, using RETFound pretrained on 1.6 million retinal images for fundus data and a fully connected neural network for age and sex.

**Main Finding:** HyMNet achieved an F1 score of 0.771, outperforming unimodal models (0.745) and models using only demographic data (0.752). Diabetes significantly impacted prediction, with an F1 score of 0.796 for diabetic patients versus 0.466 for non-diabetic patients, highlighting the advantage of multimodal deep learning in hypertension detection.

---

## 19. Foundation model-driven distributed learning for enhanced retinal age prediction.

**Journal:** Journal of the American Medical Informatics Association : JAMIA  
**Year:** 2024  
**Impact Factor (2yr):** 9.70486656200942  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/39225790/](https://pubmed.ncbi.nlm.nih.gov/39225790/)  

**Goal:** To develop a novel and computationally efficient distributed learning framework for retinal age prediction from fundus images, overcoming data shortages and enabling generalizable models.

**Data:** Fundus image data from the UK Biobank, along with data from patients with type 1 diabetes from the UK Biobank and the Brazilian Multilabel Ophthalmological Dataset (BRSET), were used.

**Main Finding:** The distributed learning framework achieved retinal age prediction performance comparable to centralized methods, with mean absolute errors around 3.6 years. The traveling model approach converged with fewer local updates than federated learning. Patients with type 1 diabetes showed significantly higher retinal age gap values than healthy controls across all models and datasets.

---

## 20. Metadata-enhanced contrastive learning from retinal optical coherence tomography images.

**Journal:** Medical image analysis  
**Year:** 2024  
**Impact Factor (2yr):** 9.280405405405403  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/39154616/](https://pubmed.ncbi.nlm.nih.gov/39154616/)  

**Goal:** To address domain-specific issues in applying conventional contrastive learning to medical images by developing a metadata-enhanced strategy that uses patient metadata to approximate true inter-image contrastive relationships.

**Data:** Two large longitudinal datasets containing 170,427 retinal optical coherence tomography (OCT) images from 7,912 patients with age-related macular degeneration (AMD), along with patient metadata including identity, eye position, and time series information.

**Main Finding:** The metadata-enhanced contrastive approach outperformed both standard contrastive methods and a retinal image foundation model in five out of six image-level downstream tasks related to AMD. Benefits were observed in both low-data and high-data regimes across tasks such as AMD stage and type classification and prediction of visual acuity.

---

## 21. A foundation model for generalizable disease detection from retinal images.

**Journal:** Nature  
**Year:** 2023  
**Impact Factor (2yr):** 16.383954695611138  
**PubMed:** [https://pubmed.ncbi.nlm.nih.gov/37704728/](https://pubmed.ncbi.nlm.nih.gov/37704728/)  

**Goal:** To develop a foundation model for generalizable disease detection from retinal images.

**Data:** Retinal images from diverse datasets, including those for eye diseases and systemic disorders.

**Main Finding:** The foundation model demonstrates strong generalizability across various diseases and datasets, enabling accurate detection of both ocular and systemic conditions from retinal images. This approach has the potential to expedite diagnosis and improve healthcare outcomes.

---

