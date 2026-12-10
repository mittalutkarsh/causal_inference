# Figures: Book

Images stay on this machine (figures/ is git-ignored); this index is committed. Descriptions come from figure-notes.json.

| file | page | size | nearest heading | description |
|---|---|---|---|---|
| p001-01.png | 1 | 1582×2048 | (before the first heading) | Cover page: newsletter-archive title art with orange and yellow wave graphics. |
| p004-01.png | 4 | 1456×635 | XGboost may be all you need | Two small regression trees whose leaf scores for each person are added to give the ensemble prediction. |
| p005-01.png | 5 | 1456×908 | XGboost may be all you need | scikit-learn flow chart for picking an algorithm by task (classification, regression, clustering, dimensionality reduction) and data size. |
| p006-01.png | 6 | 1456×1062 | XGboost may be all you need | Gradient boosting as a staircase: each stage adds another tree to the ensemble built so far. |
| p008-01.png | 8 | 1456×1276 | How to parallelize GBM | XGBoost split search: one thread per feature column finds its best split, and the main thread takes the argmax. |
| p009-01.png | 9 | 1456×1586 | How to build better trees | Split gain in plain GBM versus XGBoost: XGBoost divides by curvature plus a regulariser, framed as a bias/variance trade-off. |
| p013-01.png | 13 | 1456×2128 | The computational units | Icon catalogue of neural-network layers: convolutions, GRU, LSTM, attention, transformer blocks, embeddings, dropout, pooling, normalisation. |
| p014-01.png | 14 | 1456×1478 | The Loss functions | Formula table of regression losses: MAE, MSE, Gaussian NLL, Huber, smooth L1, log-cosh, MAPE, MSLE, Poisson. |
| p015-01.png | 15 | 1456×1268 | The Loss functions | Formula table of classification losses: cross-entropy, squared hinge, KL divergence, soft margin, focal loss. |
| p015-02.png | 15 | 1456×662 | The Loss functions | Formula table of pairwise ranking losses: margin ranking, soft pairwise hinge, pairwise logistic. |
| p016-01.png | 16 | 1456×749 | The Loss functions | Formula table of contrastive losses: cosine embedding, hinge embedding, triplet margin. |
| p016-02.png | 16 | 1456×576 | The Loss functions | Formula table of reinforcement-learning losses: Q-value regression and policy gradient. |
| p017-01.png | 17 | 1456×2045 | The Activation functions | Grid of 18 activation functions, each with its curve and formula (ReLU, GELU, Swish, Mish, sigmoid, tanh and variants). |
| p019-01.png | 19 | 1456×405 | The different kind of Embeddings | Pipeline: image into CNN into image embedding into a classifier that outputs a label. |
| p019-02.png | 19 | 1456×406 | The different kind of Embeddings | Pipeline: word embeddings into a transformer into a sentence embedding into next-word prediction. |
| p019-03.png | 19 | 1456×409 | The different kind of Embeddings | Pipeline: user and product embeddings feed a recommender network that predicts a purchase. |
| p020-01.png | 20 | 1456×406 | The different kind of Embeddings | Pipeline: image encoded by a CNN to an embedding and decoded back to an image (autoencoder). |
| p023-01.png | 23 | 1537×116 | LIME | Single equation: a linear model with three weighted features. |
| p023-02.png | 23 | 1456×498 | LIME | LIME on tabular data: sample points around one instance, score them with the model, fit a local linear surface. |
| p023-03.png | 23 | 1456×488 | LIME | LIME on text: drop words at random, score the variants, fit a local linear model. |
| p024-01.png | 24 | 1456×571 | LIME | LIME on images: split into superpixels, switch them on and off, score, fit a local linear model. |
| p025-01.png | 25 | 1456×489 | SHAP | Kernel SHAP: random feature subsets replaced by random values, scored, then a weighted local linear fit. |
| p025-02.png | 25 | 1456×561 | SHAP | Tree SHAP worked example: a feature's contribution is the change in a tree's prediction when that feature is left out. |
| p026-01.png | 26 | 1606×150 | SHAP | Single equation: a linear function written as a weighted sum of inputs. |
| p026-02.png | 26 | 967×150 | SHAP | Single equation fragment: a weight times a feature's deviation from its mean. |
| p026-03.png | 26 | 1456×401 | SHAP | Deep SHAP: contributions are backpropagated through the network and approximated linearly. |
| p028-01.png | 28 | 1445×2500 | The history of Transformers | Timeline of transformer models from 2017 to 2023, grouped into text, BERT-family, multilingual, modified and non-text branches. |
| p030-01.png | 30 | 1456×436 | Transformers: Attention is all you need! | Attention step 1: word plus position embedding, projected into query, key and value vectors. |
| p030-02.png | 30 | 1456×522 | Transformers: Attention is all you need! | Attention step 2: query-key products, softmax, then a weighted sum of values for one word. |
| p031-01.png | 31 | 1456×508 | Transformers: Attention is all you need! | Attention step 3: several heads stacked inside a transformer block with layer norms and a feed-forward layer. |
| p032-01.png | 32 | 2500×133 | Recurrent Network VS Bahdanau Attention VS Self-attention | Single equation: probability of the next word given previous words and a context vector. |
| p032-02.png | 32 | 1456×457 | Recurrent Network VS Bahdanau Attention VS Self-attention | Encoder-decoder sequence model: encoder hidden states squeezed into one context vector for the decoder. |
| p032-03.png | 32 | 1456×508 | Recurrent Network VS Bahdanau Attention VS Self-attention | Bahdanau/Luong attention: the decoder builds a context vector from attention weights over all encoder states. |
| p033-01.png | 33 | 1456×591 | Recurrent Network VS Bahdanau Attention VS Self-attention | Self-attention added to the encoder and decoder of a sequence-to-sequence model. |
| p035-01.png | 35 | 1456×484 | The different applications of Transformers | Image patches through linear layers into transformer tokens. |
| p035-02.png | 35 | 1456×489 | The different applications of Transformers | Time-series windows through LSTMs into transformer tokens. |
| p036-01.png | 36 | 1456×491 | The different applications of Transformers | Protein amino-acid sequence embedded as transformer tokens. |
| p036-02.png | 36 | 1456×681 | The different applications of Transformers | State, action and reward embedded as tokens for a transformer in reinforcement learning. |
| p039-01.png | 39 | 1456×1529 | History of Natural Language Processing | Winding timeline of natural language processing from 1949 to 2022, colour-coded by approach. |
| p041-01.png | 41 | 1228×608 | NPL metrics: quantifying human-like language performance | Formula sheet for BLEU, ROUGE and METEOR text-generation metrics. |
| p042-01.png | 42 | 1228×668 | NPL metrics: quantifying human-like language performance | Formula sheet for CIDEr and SPICE caption metrics. |
| p042-02.png | 42 | 1228×778 | NPL metrics: quantifying human-like language performance | Formula sheet for BERTScore precision, recall and F1, plus perplexity. |
| p044-01.png | 44 | 1456×1518 | The GPT-3 Family | Family tree from the GPT-3 base models (sizes shown) through fine-tuned variants to ChatGPT. |
| p046-01.png | 46 | 1456×1302 | GPT-1 vs GPT-2 vs GPT-3 | Decoder blocks of GPT-1, GPT-2 and GPT-3 side by side with layer counts and context lengths. |
| p048-01.png | 48 | 1456×853 | How to train ChatGPT | Three-step RLHF diagram: supervised fine-tuning, reward model from ranked outputs, PPO against the reward model. |
| p049-01.png | 49 | 1456×1403 | ChatGPT vs GPT-3 | Graphic of claimed ChatGPT gains over its predecessor: preference, generalisation, truthfulness, toxicity; no gain on bias. |
| p050-01.png | 50 | 1456×1513 | ChatGPT’s competitors | Architecture sketches of PEER, LaMDA and PaLM with layer counts and parameter totals. |
| p052-01.png | 52 | 1456×1579 | The Architecture | Multimodal transformer: separate image and text towers merged by a combining layer for visual question answering. |
| p053-01.png | 53 | 1456×853 | The Training | Same three-step RLHF diagram as on page 48. |
| p054-01.png | 54 | 1204×454 | The Training | Side-by-side table of an early and a later model's response to a disallowed request, showing a refusal after safety training. |
| p054-02.png | 54 | 1456×806 | The number of parameters | Scatter plot of next-word loss versus compute, with a fitted curve that predicts the largest model's loss. |
| p055-01.png | 55 | 1322×167 | The number of parameters | Single equation: power law of loss against compute. |
| p055-02.png | 55 | 1456×1102 | The number of parameters | Log-log plot of validation loss versus compute for many model sizes, with the power-law frontier. |
| p055-03.png | 55 | 1456×646 | The number of parameters | Table of compute, parameters and training tokens for T5, BERT, RoBERTa and GPT-3 models. |
| p056-01.png | 56 | 1456×1050 | The number of parameters | Plot of coding pass-rate versus compute, with a fitted curve predicting the largest model. |
| p057-01.png | 57 | 1121×790 | The number of parameters | Line plot of training compute against parameter count. |
| p058-01.png | 58 | 1456×1771 | What is a diffusion model? | Diffusion forward process (noise added step by step) and reverse process (U-Net denoising step by step). |
| p059-01.png | 59 | 1367×319 | What is a diffusion model? | Single equation: the diffusion (heat) partial differential equation. |
| p059-02.png | 59 | 907×150 | What is a diffusion model? | Single equation: a stochastic differential with Brownian noise. |
| p060-01.png | 60 | 1456×1449 | What is Stable Diffusion? | Five steps of latent text-to-image diffusion: autoencoder, text encoder, forward noise, conditioned denoiser, decode. |
| p061-01.png | 61 | 1456×1587 | Stable Diffusion vs DALLE-2 vs Imagen | Block diagrams comparing Stable Diffusion, DALL-E 2 and Imagen. |
| p063-01.png | 63 | 1456×2116 | But how do you generate those cool animations? | Interpolating between two text prompts in latent space to generate a series of in-between images. |
| p064-01.png | 64 | 1456×2213 | How to measure similarity between Text and Image data? | Contrastive image-text training: two encoders trained so matching pairs score high. |
| p066-01.png | 66 | 1456×1511 | Let’s generate music with text prompts | Music generation by fine-tuning an image diffusion model on spectrograms and converting back to audio. |
| p069-01.png | 69 | 1456×1493 | Data Parallelism | Data-parallel training: GPUs compute gradients on batches, a parameter server averages them and updates weights. |
| p070-01.png | 70 | 1456×1097 | Model parallelism | Model-parallel transformer training across GPUs, with idle blocks offloaded to CPU memory. |
| p072-01.png | 72 | 1456×1732 | Why is a TPU faster than a GPU? | CPU versus GPU versus TPU: scalar, vector and matrix multiplication units. |
| p073-01.png | 73 | 1456×1455 | The Hashing trick: how to build a recommender engine for billions of users | Hashing trick: users and products hashed into shared embedding tables for a recommender. |
| p075-01.png | 75 | 1456×881 | The overall architecture | Search query understanding: concept extraction and query expansion. |
| p075-02.png | 75 | 1456×1107 | The overall architecture | End-to-end search engine: query understanding, retrieval of about a billion documents, small and large ranking stages, logging. |
| p076-01.png | 76 | 1456×636 | The overall architecture | Close-up of query understanding feeding neural and keyword retrieval. |
| p076-02.png | 76 | 1456×1339 | The overall architecture | Close-up of the two ranking stages (about 100 and 100,000 candidates). |
| p077-01.png | 77 | 1456×941 | The overall architecture | Close-up of search results, user engagement logging and result aggregation. |
| p078-01.png | 78 | 1456×1184 | The role of PageRank | Bubble chart of six pages' scores (PageRank-style), sized by share. |
| p079-01.png | 79 | 2400×1095 | The role of PageRank | Three panels: building a web graph, filtering a query, then simple and complex ranking. |
| p080-01.png | 80 | 1456×1869 | The Offline Metrics | Table of information-retrieval metrics with formulas: hit rate, precision, AP, MAP, DCG, NDCG, ARHR. |
| p081-01.png | 81 | 1091×307 | The Offline Metrics | Single equation: a rescaled probability p' from p and a sampling factor s. |
| p082-01.png | 82 | 632×442 | The online experiments | Illustration of a search results page next to a checklist. |
| p083-01.png | 83 | 1456×1875 | The different Deployment patterns | Four deployment patterns: batch, real-time, streaming and edge. |
| p085-01.png | 85 | 1456×1704 | How to test your model in Production | Testing in production: shadow, canary, A/B, multi-armed bandit and interleaving. |
| p087-01.png | 87 | 1456×1421 | The different Inference pipelines architectures | Service patterns for model inference: monolith, single service, microservices. |
| p088-01.png | 88 | 1456×1017 | The Feature Store: The Data Throne | Feature store: stream and batch sources transformed into offline and online stores for training, serving and discovery. |
| p090-01.png | 90 | 1456×1143 | Continuous Integration - Deployment - Training (CI / CD / CT) | MLOps pipeline: experiment, continuous integration, continuous deployment and continuous training. |
| p092-01.png | 92 | 1456×1907 | Testing and monitoring | Testing and monitoring ordinary software versus ML models, which also need data tests and model monitoring. |
