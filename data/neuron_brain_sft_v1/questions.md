# From Neuron to Brain, fifth edition

## Cognitive science and AI

The questions connect neural coding to feature extraction, delayed decisions to working memory, and behavioral errors to model evaluation. Each PDF page supports the neuroscience example. The AI designs and experiments are proposed analogies. Behavioral similarity alone cannot establish a shared mechanism.

The training set contains two wordings per taught topic. A third wording tests transfer. Four topics are reserved entirely for validation.

## Training questions

**PDF page 56** · Drawing on From Neuron to Brain, Fifth Edition, how can retinal contrast coding inspire an AI edge filter?

Opposing center and surround responses emphasize local brightness differences. An analogous AI filter subtracts a neighborhood average from the center, so uniform illumination largely cancels.

**PDF page 56** · Why would subtracting surrounding brightness help a vision system find edges?

Opposing center and surround responses emphasize local brightness differences. An analogous AI filter subtracts a neighborhood average from the center, so uniform illumination largely cancels.

**PDF page 60** · Drawing on From Neuron to Brain, Fifth Edition, which competing accounts of orientation tuning could a vision model compare?

The chapter contrasts selectivity inherited from incoming signals with sharpening by local inhibition. In a vision model, compare orientation tuning with and without lateral connections to distinguish these contributions.

**PDF page 60** · How could an AI researcher test whether lateral connections sharpen orientation selectivity?

The chapter contrasts selectivity inherited from incoming signals with sharpening by local inhibition. In a vision model, compare orientation tuning with and without lateral connections to distinguish these contributions.

**PDF page 63** · Drawing on From Neuron to Brain, Fifth Edition, how can a neuron sensitive to a line ending inspire a vision feature detector?

Some visual neurons prefer an oriented edge ending at a particular position. An AI endpoint detector could combine evidence for an edge with evidence that it stops there.

**PDF page 63** · Why might a model respond differently to a short bar and a continuing edge of the same orientation?

Some visual neurons prefer an oriented edge ending at a particular position. An AI endpoint detector could combine evidence for an edge with evidence that it stops there.

**PDF page 83** · Drawing on From Neuron to Brain, Fifth Edition, how could specialization beyond V1 inform multi-task computer vision?

Different visual association regions contribute to analyzing features such as depth, color, movement and faces. A multi-task vision network could share early features and specialize its output heads for different tasks.

**PDF page 83** · Which tasks could share early visual features but use specialized prediction heads?

Different visual association regions contribute to analyzing features such as depth, color, movement and faces. A multi-task vision network could share early features and specialize its output heads for different tasks.

**PDF page 344** · Drawing on From Neuron to Brain, Fifth Edition, how can short-term synaptic facilitation and depression inspire a stateful AI connection?

Repeated input can temporarily increase or decrease synaptic responses. An AI model could represent this history with a changing gain that modulates the next signal.

**PDF page 344** · Why might identical inputs produce different outputs in a model of short-term synaptic plasticity?

Repeated input can temporarily increase or decrease synaptic responses. An AI model could represent this history with a changing gain that modulates the next signal.

**PDF page 415** · Drawing on From Neuron to Brain, Fifth Edition, how might receptor adaptation guide the design of a temporal feature encoder?

A rapidly adapting receptor emphasizes changes in stretch, while a sustained response carries information about continuing stretch. An AI sensor could encode both the current level and its change over time.

**PDF page 415** · Which two signals could a model use to distinguish a new stretch from a maintained one?

A rapidly adapting receptor emphasizes changes in stretch, while a sustained response carries information about continuing stretch. An AI sensor could encode both the current level and its change over time.

**PDF page 504** · Drawing on From Neuron to Brain, Fifth Edition, how could a tactile AI decoder use spike timing to estimate vibration frequency?

A sequence of skin indentations evokes a sequence of spikes. An AI decoder can use the timing between events to estimate how often a vibration repeats.

**PDF page 504** · Which temporal feature of a regular spike train could help a robot estimate vibration frequency?

A sequence of skin indentations evokes a sequence of spikes. An AI decoder can use the timing between events to estimate how often a vibration repeats.

**PDF page 508** · Drawing on From Neuron to Brain, Fifth Edition, how could a recurrent network model working memory during delayed vibration comparison?

During the delay, activity in several regions retained information about the first vibration. A recurrent model could carry a representation of that frequency in its hidden state until the second arrives.

**PDF page 508** · What must a sequence model retain between two vibrations to compare them later?

During the delay, activity in several regions retained information about the first vibration. A recurrent model could carry a representation of that frequency in its hidden state until the second arrives.

**PDF page 510** · Drawing on From Neuron to Brain, Fifth Edition, how can the vibration comparison study inspire error analysis in an AI classifier?

Errors in the neural representation of the frequency difference predicted behavioral errors. In AI, compare an intermediate decoder's mistakes with the model's choices on the same trials. Agreement alone cannot establish causality.

**PDF page 510** · Why compare a model's intermediate estimates with its final mistakes trial by trial?

Errors in the neural representation of the frequency difference predicted behavioral errors. In AI, compare an intermediate decoder's mistakes with the model's choices on the same trials. Agreement alone cannot establish causality.

**PDF page 518** · Drawing on From Neuron to Brain, Fifth Edition, how could an AI system perform the motion comparison task described in the book?

The task asks whether two motion directions match. An AI model could encode both directions and compare them, retaining the sample representation until the test appears.

**PDF page 518** · What information must a video model preserve to judge whether two motion directions match?

The task asks whether two motion directions match. An AI model could encode both directions and compare them, retaining the sample representation until the test appears.

**PDF page 521** · Drawing on From Neuron to Brain, Fifth Edition, how can recall from different portraits inspire image retrieval by identity?

Different portraits of a familiar person can cue the same identity and memories. In AI retrieval, an embedding can bring distinct depictions of the same person close together despite changes in style.

**PDF page 521** · Why might a search system use identity embeddings for photographs and stylized portraits?

Different portraits of a familiar person can cue the same identity and memories. In AI retrieval, an embedding can bring distinct depictions of the same person close together despite changes in style.

**PDF page 642** · Drawing on From Neuron to Brain, Fifth Edition, why does success on a cognitive task leave open how the brain performs it?

The authors describe major gaps in explanations of higher brain functions. An AI system can reproduce a behavior through a different mechanism, so matching performance alone cannot establish biological equivalence.

**PDF page 642** · What can an AI model's behavioral accuracy tell us about the biological mechanism behind a task?

The authors describe major gaps in explanations of higher brain functions. An AI system can reproduce a behavior through a different mechanism, so matching performance alone cannot establish biological equivalence.

## Reserved wordings

**PDF page 56** · What happens to a center-surround filter when brightness rises equally everywhere?

Opposing center and surround responses emphasize local brightness differences. An analogous AI filter subtracts a neighborhood average from the center, so uniform illumination largely cancels.

**PDF page 60** · What would comparing feedforward and laterally connected vision models reveal about edge tuning?

The chapter contrasts selectivity inherited from incoming signals with sharpening by local inhibition. In a vision model, compare orientation tuning with and without lateral connections to distinguish these contributions.

**PDF page 63** · Which spatial cue distinguishes an endpoint detector from a simple orientation detector?

Some visual neurons prefer an oriented edge ending at a particular position. An AI endpoint detector could combine evidence for an edge with evidence that it stops there.

**PDF page 83** · Why might an AI model use different outputs for depth estimation and face recognition?

Different visual association regions contribute to analyzing features such as depth, color, movement and faces. A multi-task vision network could share early features and specialize its output heads for different tasks.

**PDF page 344** · What could a time-varying gain represent in a neural model of recent activity?

Repeated input can temporarily increase or decrease synaptic responses. An AI model could represent this history with a changing gain that modulates the next signal.

**PDF page 415** · Why pair a change detector with a sustained sensor in an AI system?

A rapidly adapting receptor emphasizes changes in stretch, while a sustained response carries information about continuing stretch. An AI sensor could encode both the current level and its change over time.

**PDF page 504** · What information about repeated touches can an event-based encoder preserve?

A sequence of skin indentations evokes a sequence of spikes. An AI decoder can use the timing between events to estimate how often a vibration repeats.

**PDF page 508** · Where could a recurrent AI model store the first stimulus during a delay?

During the delay, activity in several regions retained information about the first vibration. A recurrent model could carry a representation of that frequency in its hidden state until the second arrives.

**PDF page 510** · What can correlated errors in a hidden representation and a decision suggest about processing?

Errors in the neural representation of the frequency difference predicted behavioral errors. In AI, compare an intermediate decoder's mistakes with the model's choices on the same trials. Agreement alone cannot establish causality.

**PDF page 518** · Which decision must a model make after seeing the sample and test motion stimuli?

The task asks whether two motion directions match. An AI model could encode both directions and compare them, retaining the sample representation until the test appears.

**PDF page 521** · What should an image retrieval model preserve when the artistic style of a portrait changes?

Different portraits of a familiar person can cue the same identity and memories. In AI retrieval, an embedding can bring distinct depictions of the same person close together despite changes in style.

**PDF page 642** · Which inference about human cognition would require more evidence than an AI matching human scores?

The authors describe major gaps in explanations of higher brain functions. An AI system can reproduce a behavior through a different mechanism, so matching performance alone cannot establish biological equivalence.

## Held-out topics

**PDF page 70** · Drawing on From Neuron to Brain, Fifth Edition, how might parallel processing of color and motion inspire a video model?

The book describes parallel processing of color and motion. An AI analogy is to give a video model separate branches for color patterns and temporal change before combining their outputs.

**PDF page 70** · Which visual properties could separate spatial and temporal branches analyze?

The book describes parallel processing of color and motion. An AI analogy is to give a video model separate branches for color patterns and temporal change before combining their outputs.

**PDF page 70** · Why might a vision architecture process changes over time separately from color?

The book describes parallel processing of color and motion. An AI analogy is to give a video model separate branches for color patterns and temporal change before combining their outputs.

**PDF page 502** · Drawing on From Neuron to Brain, Fifth Edition, how could the book's discussion of visual invariance guide an object recognition test?

Recognition can remain stable across changes in lighting and viewpoint. Test an AI model on new views of familiar objects and check whether it preserves identity while distinguishing different objects.

**PDF page 502** · Why evaluate an image classifier on unfamiliar views of known objects?

Recognition can remain stable across changes in lighting and viewpoint. Test an AI model on new views of familiar objects and check whether it preserves identity while distinguishing different objects.

**PDF page 502** · What should stay stable when a recognition model sees the same object under different lighting?

Recognition can remain stable across changes in lighting and viewpoint. Test an AI model on new views of familiar objects and check whether it preserves identity while distinguishing different objects.

**PDF page 514** · Drawing on From Neuron to Brain, Fifth Edition, how could an AI researcher adapt the logic of visual adaptation to test representation invariance?

The study uses reduced responses after repetition to probe whether altered images recruit the same population. An AI analogue compares internal representations across size or contrast changes and across different identities.

**PDF page 514** · Which image pairs help distinguish identity coding from sensitivity to contrast in a vision network?

The study uses reduced responses after repetition to probe whether altered images recruit the same population. An AI analogue compares internal representations across size or contrast changes and across different identities.

**PDF page 514** · Why compare altered views of one object with images of different objects when probing a hidden layer?

The study uses reduced responses after repetition to probe whether altered images recruit the same population. An AI analogue compares internal representations across size or contrast changes and across different identities.

**PDF page 645** · Drawing on From Neuron to Brain, Fifth Edition, how can lesion studies inspire an ablation experiment in AI?

Neurologists relate damage to lost abilities. In an AI ablation study, disable a component and measure the change in performance. A loss shows dependence under those test conditions, not exclusive localization of the ability.

**PDF page 645** · Why does a drop in accuracy after disabling a network component require careful interpretation?

Neurologists relate damage to lost abilities. In an AI ablation study, disable a component and measure the change in performance. A loss shows dependence under those test conditions, not exclusive localization of the ability.

**PDF page 645** · What can removing a component reveal about its role in a cognitive model?

Neurologists relate damage to lost abilities. In an AI ablation study, disable a component and measure the change in performance. A loss shows dependence under those test conditions, not exclusive localization of the ability.
