# The Deep Learning Revolution

Terrence J. Sejnowski  /  Expanded question set

84 topics across 18 chapters. Page numbers refer to the PDF.

Each training topic has one reserved wording. All questions on the held pages are reserved.

## Train New

### Chapter 1 / PDF page 15

Learning algorithms extract information from raw data. Sejnowski distinguishes that step from building knowledge, understanding and eventually wisdom.

- In The Deep Learning Revolution, what does the refinery analogy say about machine learning?

- How does Sejnowski connect data to wisdom?

- Where do learning algorithms fit in the progression from data to understanding?

### Chapter 1 / PDF page 16

Stanley, a self-driving vehicle developed by Sebastian Thrun's Stanford team, won the 2005 DARPA Grand Challenge.

- In The Deep Learning Revolution, which vehicle won the 2005 DARPA Grand Challenge?

- What did Sebastian Thrun's team achieve with Stanley in 2005?

- When did Stanley win the DARPA Grand Challenge?

### Chapter 1 / PDF page 20

Training on paragraphs gives a translation model context across sentence boundaries. Sejnowski proposed this to improve continuity between translated sentences.

- In The Deep Learning Revolution, why did Sejnowski suggest training translation networks on paragraphs?

- What translation problem could a wider context address?

- How might paragraph-level training help a translator maintain continuity?

### Chapter 2 / PDF page 39

Blocks World restricted the visual scene to simple stackable blocks. That reduced the variety of objects and arrangements that a vision system had to interpret.

- In The Deep Learning Revolution, how did Blocks World simplify machine vision?

- Why did early AI researchers work with rectangular blocks?

- What restriction made the MIT vision task easier to study?

### Chapter 2 / PDF page 40

Changing orientation moves features to different pixel positions. A fixed pixel template can miss the same object in a different pose.

- In The Deep Learning Revolution, why can a pixel template fail to recognize a rotated object?

- How does a change of pose affect direct image matching?

### Chapter 2 / PDF page 46

In the fly, the circuitry of the eye implements visual processing. Evolution shaped the networks that perform these computations.

- In The Deep Learning Revolution, where are the fly's visual algorithms implemented?

- How did evolution shape the fly's vision system?

- What does the fly eye illustrate about the relationship between computation and circuitry?

### Chapter 2 / PDF page 47

Deep networks learn features that distinguish objects from examples, reducing the need for engineers to specify the features by hand.

- In The Deep Learning Revolution, what part of visual recognition does deep learning automate?

- How does a deep vision system learn which features matter?

- Why does automatic feature discovery help computer vision?

### Chapter 3 / PDF page 51

Many parts of a neural network process information concurrently. The book compares this organization with massively parallel computers.

- In The Deep Learning Revolution, how does neural processing resemble a massively parallel computer?

- Which computational property do brains and powerful parallel machines share?

- What does parallelism mean in the comparison between brains and computers?

### Chapter 3 / PDF page 52

The perceptron adjusts weights incrementally. Its convergence guarantee requires a separating set of weights to exist and sufficient training examples.

- In The Deep Learning Revolution, when is a perceptron guaranteed to find suitable weights?

- What conditions allow the perceptron learning rule to converge?

### Chapter 3 / PDF page 53

Frank Rosenblatt invented the perceptron, an early network for learning classification from examples.

- In The Deep Learning Revolution, who invented the perceptron?

- Which early classification network did Frank Rosenblatt invent?

### Chapter 3 / PDF page 54

A basic perceptron routes input values through weighted connections to a single output neuron that makes a classification decision.

- In The Deep Learning Revolution, what is the architecture of a basic perceptron?

- How do the inputs reach the output unit in a perceptron?

- Which component combines the weighted inputs in a simple perceptron?

### Chapter 3 / PDF page 59

A single perceptron creates a linear decision boundary. It fails on point sets whose classes cannot be separated by a straight line in two dimensions.

- In The Deep Learning Revolution, why can a single perceptron fail on a simple two-dimensional problem?

- Which kind of decision boundary limits a basic perceptron?

- When can no choice of perceptron weights separate two classes of points?

### Chapter 4 / PDF page 63

A distributed representation uses activity across many neurons. Overlap between patterns can encode similarities while differences distinguish individual concepts.

- In The Deep Learning Revolution, how can a population of neurons represent related concepts?

- Why represent cups with activity patterns across many neurons?

- What can overlapping neural representations tell us about similarity?

### Chapter 4 / PDF page 65

David Marr modeled learning in the cerebellum, a brain structure involved in rapid motor control.

- In The Deep Learning Revolution, which brain structure did David Marr model in his doctoral research?

- What type of learning model did Marr develop for motor control?

- How does Marr's doctoral work connect neural networks to movement?

### Chapter 4 / PDF page 69

The network level concerns groups of interconnected neurons. Sejnowski highlights this level as relatively poorly understood and as the scale modeled by artificial neural networks.

- In The Deep Learning Revolution, which level of brain organization do artificial neural networks model in Figure 4.4?

- What makes the network level important in computational neuroscience?

- Where does Sejnowski locate a gap between our understanding of cells and whole nervous systems?

### Chapter 5 / PDF page 77

As sensory signals pass through successive stages, each stage transforms the representation produced by the preceding one.

- In The Deep Learning Revolution, what happens to an image signal during bottom-up visual processing?

- How do successive visual stages build on earlier stages?

- Why is bottom-up vision described as a sequence of transformations?

### Chapter 5 / PDF page 79

In the example, early visual deprivation shifted cortical responses toward the open eye. This illustrates how experience shapes developing visual circuits.

- In The Deep Learning Revolution, what does the example of early visual deprivation show about cortical plasticity?

- How did visual cortical responses change in the monocular deprivation example?

### Chapter 5 / PDF page 87

Different areas in the visual hierarchy specialize in distinct aspects of a scene, such as the perception of form.

- In The Deep Learning Revolution, how is processing divided among higher visual areas?

- Which visual ability illustrates specialization in the cortical hierarchy?

- What does specialization mean in the hierarchy of visual areas?

### Chapter 5 / PDF page 88

Retinal ganglion cells send signals to the lateral geniculate nucleus in the thalamus. Relay cells there project to primary visual cortex, or V1.

- In The Deep Learning Revolution, which route carries retinal signals to primary visual cortex?

- Where do retinal ganglion cells send visual signals on the way to V1?

- How does the thalamus relay visual information to the cortex?

### Chapter 6 / PDF page 93

Blind source separation recovers individual signals from a mixture without prior knowledge of the original sources.

- In The Deep Learning Revolution, what is blind source separation in the cocktail party problem?

- Why is separating unfamiliar voices from mixed recordings called blind separation?

### Chapter 6 / PDF page 94

Independent component analysis separates mixed signals by exploiting statistical independence between the underlying sources.

- In The Deep Learning Revolution, how does independent component analysis address the cocktail party problem?

- Which algorithm exploits independence to separate unknown signals?

### Chapter 6 / PDF page 95

A sparse reconstruction needs only a small subset of the available components to represent an image patch.

- In The Deep Learning Revolution, what makes an image reconstruction sparse in ICA?

- Why can a patch be called sparse even when many components are available?

### Chapter 6 / PDF page 96

PCA finds perpendicular directions of high variance. ICA seeks independent components, which can separate sources that remain mixed along the principal axes.

- In The Deep Learning Revolution, how do PCA and ICA differ in the microphone example?

- Why can principal components still contain mixtures of the original signals?

- Which method seeks independent sources rather than perpendicular axes of high variance?

### Chapter 6 / PDF page 97

Unsupervised learning discovers patterns in the statistical relationships among observations without requiring labeled examples.

- In The Deep Learning Revolution, what can unsupervised learning discover in a dataset?

- How can a learning algorithm find structure without labels?

- Which approach can uncover previously unknown statistical patterns?

### Chapter 6 / PDF page 99

ICA separates components of scalp recordings so that electrical artifacts from blinking or muscle activity can be distinguished from brain signals.

- In The Deep Learning Revolution, how does ICA help clean EEG recordings?

- Which sources of interference contaminate the scalp signals in the EEG example?

- Why separate independent components before interpreting an EEG?

### Chapter 7 / PDF page 105

A partial cue activates a stored pattern. The network completes the missing parts, so the content itself serves as the retrieval key.

- In The Deep Learning Revolution, how does a Hopfield network retrieve a content-addressable memory?

- What does a Hopfield network do with a partial memory cue?

### Chapter 7 / PDF page 107

In the Hebbian weight update, the learning rate scales the product of the two unit activities. A larger rate gives a larger change for the same nonzero product.

- In The Deep Learning Revolution, what does alpha control in the Hebbian weight update?

- How does the learning rate change the effect of a fixed pair of activities?

- Which factor scales the weight adjustment in the Hopfield learning equation?

### Chapter 7 / PDF page 110

Visible units interact with the outside world. Hidden units represent internal features that influence the network.

- In The Deep Learning Revolution, how do visible and hidden units differ in a Boltzmann machine?

- Which units represent internal features in a Boltzmann machine?

### Chapter 7 / PDF page 113

Hebb proposed that repeated coordinated activity of two connected neurons strengthens the synapse between them.

- In The Deep Learning Revolution, how does Hebbian learning change a synapse?

- What did Donald Hebb predict about neurons that repeatedly fire together?

### Chapter 7 / PDF page 114

Subtracting correlations produced by the network itself counters its tendency to reinforce its own patterns and ignore the training data.

- In The Deep Learning Revolution, why subtract internally generated correlations in Boltzmann learning?

- What could happen if a Boltzmann machine only strengthened its own patterns?

- How does the negative contribution keep Boltzmann learning responsive to external observations?

### Chapter 7 / PDF page 118

Successive layers learn from representations produced by earlier layers. Repeating unsupervised Boltzmann learning builds increasingly complex features.

- In The Deep Learning Revolution, how can repeated Boltzmann learning build a deep network?

- What does another layer of unsupervised learning add to the feature representation?

- Why stack layers trained on the outputs of earlier layers?

### Chapter 8 / PDF page 121

A massively parallel architecture can perform many independent updates at once, reducing the number of sequential steps needed for a computation.

- In The Deep Learning Revolution, why can parallel hardware speed up neural computation?

- How does massive parallelism differ from the sequential architecture described in Chapter 8?

- What limits a machine that performs only one update at a time?

### Chapter 8 / PDF page 123

The network compares its output with a target and propagates the error backward to adjust earlier weights according to their contribution to the error.

- In The Deep Learning Revolution, how does backpropagation train hidden layers?

- Why does a hidden weight change after a prediction error?

### Chapter 8 / PDF page 124

Backpropagation was more computationally efficient than Boltzmann machine learning in the comparison Sejnowski describes. This accelerated experimentation with multilayer networks.

- In The Deep Learning Revolution, why did backpropagation accelerate neural network research?

- Which training algorithm offered a practical efficiency advantage over Boltzmann learning?

- How did the efficiency of backpropagation affect research progress?

### Chapter 8 / PDF page 131

With enough training examples and sufficient network capacity, learning can discover representations that work on previously unseen inputs.

- In The Deep Learning Revolution, what conditions help a network learn a representation that generalizes?

- How can network capacity and training examples affect generalization?

- When can a learned representation work on new inputs according to Sejnowski?

### Chapter 9 / PDF page 142

A convolution slides a small filter across an image. Its responses at successive positions form a feature map.

- In The Deep Learning Revolution, how does convolution create an image feature map?

- What does a sliding filter produce in a convolutional network?

### Chapter 9 / PDF page 143

Pooling combines nearby feature responses so that small changes in position have less effect on the output. The book compares this with complex cells in visual cortex.

- In The Deep Learning Revolution, why pool filter responses across a patch of an image?

- How can pooling make a feature response less sensitive to location?

- Which operation in a convolutional layer helps produce local invariance?

### Chapter 9 / PDF page 145

An investigator can inspect activity in every artificial unit and trace how successive layers transform the information.

- In The Deep Learning Revolution, why are artificial networks useful for studying internal representations?

- What can researchers observe by recording from every unit in a deep network?

- How can a researcher trace information through successive layers of a vision model?

### Chapter 9 / PDF page 146

Some prefrontal neurons remained active after a location cue disappeared. Their sustained activity during the delay provided a possible mechanism for working memory.

- In The Deep Learning Revolution, how can persistent neural activity support working memory?

- Where did researchers observe sustained firing during a memory delay?

### Chapter 9 / PDF page 147

The generator produces synthetic images to fool a discriminator. The discriminator learns to distinguish real images from generated ones.

- In The Deep Learning Revolution, how do the two networks in a GAN compete?

- What roles do the generator and discriminator play in adversarial learning?

### Chapter 9 / PDF page 148

The convolutional network detects objects in the photograph. A recurrent network then turns that information into a sequence of words describing the scene.

- In The Deep Learning Revolution, how do convolutional and recurrent networks cooperate in image captioning?

- Which part of the captioning system produces the words?

- What information passes from the CNN to the RNN in the photograph example?

### Chapter 9 / PDF page 149

Limited computing resources and labeled data restricted early demonstrations to small problems. Researchers could not yet tell how the algorithms would scale.

- In The Deep Learning Revolution, why did early learning algorithms take years to show their practical impact?

- What constrained large-scale neural network experiments in the 1980s?

### Chapter 10 / PDF page 156

A final win or loss evaluates the whole game. It does not identify which earlier moves deserve credit or blame.

- In The Deep Learning Revolution, why is a final game outcome a difficult learning signal?

- What is the credit assignment problem in self-play?

### Chapter 10 / PDF page 159

The example predicts future reward by weighting the sensory signals associated with yellow and blue flowers and adding their contributions.

- In The Deep Learning Revolution, how does the flower example compute predicted reward?

- Which sensory inputs contribute to the reward prediction for flowers?

- What role do the weights play in the yellow and blue flower example?

### Chapter 10 / PDF page 161

TD-Gammon uses temporal difference learning, an algorithm inspired by experiments on how animals learn.

- In The Deep Learning Revolution, which learning algorithm is central to TD-Gammon?

- Where did the inspiration for the learning rule behind TD-Gammon come from?

- How does TD-Gammon connect animal learning research with game playing?

### Chapter 10 / PDF page 163

Brief changes in dopamine neuron activity signal a reward prediction error, the difference between received and expected reward.

- In The Deep Learning Revolution, what do transient changes in dopamine neuron activity signal?

- How is reward prediction error related to dopamine activity?

### Chapter 10 / PDF page 165

A discount factor of zero counts only immediate reward. At one, future rewards receive equal weight regardless of delay.

- In The Deep Learning Revolution, how does the discount factor control the time horizon of reward learning?

- When does a reinforcement learner consider only the immediate reward?

- What changes as the reward discount factor moves from zero to one?

### Chapter 11 / PDF page 174

After the 1987 conference, participants gathered at Keystone and organized themselves into smaller workshops to exchange ideas across fields.

- In The Deep Learning Revolution, where did participants meet after the 1987 neural information processing conference?

- How did the 1987 participants organize discussions after the main meeting?

- What role did the Keystone workshop play in early interdisciplinary exchange?

### Chapter 11 / PDF page 177

At the 2012 Lake Tahoe meeting, Geoffrey Hinton and his students reported that deep neural networks substantially outperformed earlier approaches to image object recognition.

- In The Deep Learning Revolution, what result marked the emergence of deep learning at the 2012 NIPS conference?

- Which task showed a striking performance improvement at Lake Tahoe in 2012?

- Why does Sejnowski emphasize the object recognition results presented in 2012?

### Chapter 11 / PDF page 179

Sejnowski groups three advances about thirty years apart: perceptrons in the 1950s, multilayer learning in the 1980s and deep learning in the 2010s.

- In The Deep Learning Revolution, which three waves of neural network research does Sejnowski identify?

- How does the author divide the history of neural learning into three periods?

- When did the three major advances in the author's historical comparison occur?

### Chapter 12 / PDF page 187

The robot baby responded to a person's smile by smiling back. Such interactions let researchers study cognition through reciprocal social behavior.

- In The Deep Learning Revolution, how did the robot baby respond to a smile?

- What social interaction did the robot baby reproduce?

- Why build a robot that reacts to human facial expressions when studying cognition?

### Chapter 12 / PDF page 198

The course emphasizes that unconscious processing can continue while conscious attention is occupied by another activity.

- In The Deep Learning Revolution, what does the learning course emphasize about unconscious processing?

- How might stepping away from a problem still contribute to learning?

- When can unconscious processing continue during a break from focused work?

### Chapter 12 / PDF page 203

Improvement on a practiced task does not guarantee gains on other tasks. Sejnowski contrasts evidence of transfer in reaction-time games with more limited transfer in many specialized memory games.

- In The Deep Learning Revolution, why is transfer important when evaluating brain training?

- What distinguishes improvement on a practiced game from a transferable skill?

- Which types of games does Sejnowski contrast when discussing transfer?

### Chapter 13 / PDF page 209

A cell in the two-dimensional grid is on or off. Its next state depends on local rules involving its eight neighbors, yet repeated updates produce complex patterns such as gliders.

- In The Deep Learning Revolution, how can simple local rules produce gliders in a cellular automaton?

- Which nearby cells influence an update in the two-dimensional example?

- What states can cells occupy in the binary grid example?

### Chapter 13 / PDF page 212

Many neurons can work in parallel during one step. This reduces the number of sequential steps, or logical depth, needed for some computations.

- In The Deep Learning Revolution, why can parallel neural activity reduce logical depth?

- How does the amount of work per step affect the depth of a computation?

- What enables a brain to accomplish many operations in a single processing step?

### Chapter 13 / PDF page 213

A learning algorithm searches for another algorithm, represented by the trained network. Different starting states can produce different networks with similar performance.

- In The Deep Learning Revolution, why does Sejnowski call a learning algorithm a meta-algorithm?

- What does a training algorithm discover in the space of possible networks?

- How can different initializations yield several equally useful networks?

### Chapter 14 / PDF page 220

Processing in the retina is largely analog before the ganglion cells transmit the result to the brain as all-or-none spikes.

- In The Deep Learning Revolution, where does the retinal pathway convert analog processing into spike signals?

- How do retinal ganglion cells send visual information to the brain?

- What type of output follows analog processing in the retina?

### Chapter 14 / PDF page 221

The physical behavior of a transistor near threshold resembles aspects of ion-channel behavior in neuronal membranes. This makes analog circuits useful for emulating neural dynamics.

- In The Deep Learning Revolution, why can near-threshold transistors be useful in neuromorphic circuits?

- Which biological structures resemble the transistor behavior described by Sejnowski?

- How does transistor physics connect to the biophysics of neurons?

### Chapter 14 / PDF page 226

An event-based vision sensor reports changes as spikes. Pixels that detect no relevant change stay silent, reducing redundant output.

- In The Deep Learning Revolution, why can a dynamic vision sensor encode a scene efficiently?

- How does the output of a spike-based camera differ from repeated full frames?

- When can a pixel in an event-based camera stay silent?

### Chapter 15 / PDF page 231

A phone encodes speech into bits, transmits them over communication channels and decodes the received digital signal into sound.

- In The Deep Learning Revolution, how does the phone example illustrate encoding and decoding?

- What happens to speech between a phone microphone and a remote listener?

- Where is a transmitted digital voice signal turned back into sound?

### Chapter 15 / PDF page 236

Uniform signals are highly predictable. Changes across space or time provide new information, so sensory systems often emphasize changes.

- In The Deep Learning Revolution, why do sensory systems emphasize changes in signals?

- What makes a uniform image less informative than one with varying intensity?

- How does predictability affect the information carried by a signal?

### Chapter 15 / PDF page 237

Higher cortical levels send predictions downward. Earlier levels pass prediction errors upward, reporting what the predictions failed to explain.

- In The Deep Learning Revolution, how does information flow between cortical levels in predictive coding?

- Which signals travel upward in the predictive coding account of vision?

### Chapter 15 / PDF page 240

Recordings during sleep spindles revealed rotating waves across the cortical surface. These spindles are associated with memory consolidation.

- In The Deep Learning Revolution, what activity pattern was recorded across the cortex during sleep spindles?

- Which sleep events linked to memory consolidation showed rotating waves?

- How did electrical activity travel across the cortex in the sleep recording example?

### Chapter 16 / PDF page 249

A limited set of pictures cannot establish that a cell responds exclusively to one person. Recording a responsive neuron also gives no reason to assume it is the only such cell.

- In The Deep Learning Revolution, why is the Halle Berry neuron example insufficient to prove that one cell represents one person?

- What limits the claim that the recorded neuron responded only to Halle Berry?

- How could many neurons participate even if one recorded cell appears highly selective?

### Chapter 16 / PDF page 250

Several units carry overlapping information about an object. Removing one unit can leave enough information in the others to preserve recognition.

- In The Deep Learning Revolution, why can object recognition survive the loss of one selective unit?

- How does redundancy make a neural representation robust?

- What protects a classifier when one object-sensitive neuron is removed?

### Chapter 16 / PDF page 251

In the flash-lag illusion a brief flash appears behind a moving object even when they are aligned at the instant of the flash.

- In The Deep Learning Revolution, what is the flash-lag effect?

- How does the airplane taillight example illustrate a timing illusion?

- Where does a flash appear relative to a moving object in the flash-lag illusion?

### Chapter 17 / PDF page 257

Much of the brain's processing lies outside conscious awareness. Introspection therefore reveals only a small part of how the brain works.

- In The Deep Learning Revolution, why does introspection reveal only part of cognition?

- What does the iceberg analogy suggest about conscious awareness?

- How does unconscious processing limit self-observation?

### Chapter 17 / PDF page 264

The learned vectors encode a similar relationship between different countries and their capitals. The model acquired this structure without explicit labels defining a capital city.

- In The Deep Learning Revolution, how can word vectors encode the country-to-capital relationship?

- What regularity appears in the vectors between countries and their capitals?

- Why is the capital-city example evidence of implicit learning?

### Chapter 17 / PDF page 265

Sejnowski argues that behaviorism and cognitive science both neglected the biological brain despite their different approaches to explaining behavior.

- In The Deep Learning Revolution, what criticism does Sejnowski make of both behaviorism and cognitive science?

- Which omission does the author see in two opposing approaches to behavior?

- How were behaviorism and cognitive science alike in the author's account?

### Chapter 18 / PDF page 273

The roundworm C. elegans has a compact nervous system of 302 neurons in the example. Researchers can follow individual cells through development.

- In The Deep Learning Revolution, why is C. elegans useful for studying development and nervous systems?

- Which small model organism with 302 neurons does the book describe?

- How many neurons does the roundworm in the chapter on deep intelligence have?

### Chapter 18 / PDF page 276

A vehicle can use radar or lidar to probe its surroundings and navigate. Engineers can borrow a principle from bat echolocation without knowing what a bat experiences.

- In The Deep Learning Revolution, how can bat-like sensing inspire autonomous navigation?

- Which technologies illustrate active sensing in a self-driving car?

- Why can engineers borrow a sensing strategy without understanding an animal's subjective experience?

### Chapter 18 / PDF page 279

Temporal difference learning can produce complex behavior through reinforcement. Sejnowski argues that deep learning in the human cortex adds further complexity.

- In The Deep Learning Revolution, how does Sejnowski connect reinforcement learning to deep intelligence?

- What role does cortical learning play in the author's account of complex human behavior?

- Which reward-learning mechanism does the final chapter connect to complex behavior?

## Validation Paraphrases

### Chapter 1 / PDF page 15

Learning algorithms extract information from raw data. Sejnowski distinguishes that step from building knowledge, understanding and eventually wisdom.

- Why does extracting information from data fall short of wisdom?

### Chapter 1 / PDF page 16

Stanley, a self-driving vehicle developed by Sebastian Thrun's Stanford team, won the 2005 DARPA Grand Challenge.

- Which self-driving project won the competition described in the opening driving example?

### Chapter 1 / PDF page 20

Training on paragraphs gives a translation model context across sentence boundaries. Sejnowski proposed this to improve continuity between translated sentences.

- Which unit of text did the author suggest using to connect successive translations?

### Chapter 2 / PDF page 39

Blocks World restricted the visual scene to simple stackable blocks. That reduced the variety of objects and arrangements that a vision system had to interpret.

- Which feature of Blocks World reduced the complexity of visual input?

### Chapter 2 / PDF page 40

Changing orientation moves features to different pixel positions. A fixed pixel template can miss the same object in a different pose.

- What makes two views of the same bird hard to match pixel by pixel?

### Chapter 2 / PDF page 46

In the fly, the circuitry of the eye implements visual processing. Evolution shaped the networks that perform these computations.

- Why does Sejnowski describe visual computation in a fly as embedded?

### Chapter 2 / PDF page 47

Deep networks learn features that distinguish objects from examples, reducing the need for engineers to specify the features by hand.

- Which design task moves from the programmer to the learning algorithm in image recognition?

### Chapter 3 / PDF page 51

Many parts of a neural network process information concurrently. The book compares this organization with massively parallel computers.

- Why compare a network of neurons with a machine using many processors?

### Chapter 3 / PDF page 52

The perceptron adjusts weights incrementally. Its convergence guarantee requires a separating set of weights to exist and sufficient training examples.

- Why does the perceptron guarantee depend on separability?

### Chapter 3 / PDF page 53

Frank Rosenblatt invented the perceptron, an early network for learning classification from examples.

- What contribution did Rosenblatt make to neural networks?

### Chapter 3 / PDF page 54

A basic perceptron routes input values through weighted connections to a single output neuron that makes a classification decision.

- How many output neurons perform the decision in the basic perceptron diagram?

### Chapter 3 / PDF page 59

A single perceptron creates a linear decision boundary. It fails on point sets whose classes cannot be separated by a straight line in two dimensions.

- How can a small classification problem defeat a single linear unit?

### Chapter 4 / PDF page 63

A distributed representation uses activity across many neurons. Overlap between patterns can encode similarities while differences distinguish individual concepts.

- Where is information about similarities and differences stored in a population code?

### Chapter 4 / PDF page 65

David Marr modeled learning in the cerebellum, a brain structure involved in rapid motor control.

- Where did Marr study the neural basis of fast motor control in his early model?

### Chapter 4 / PDF page 69

The network level concerns groups of interconnected neurons. Sejnowski highlights this level as relatively poorly understood and as the scale modeled by artificial neural networks.

- How does Figure 4.4 connect biological levels of investigation to artificial networks?

### Chapter 5 / PDF page 77

As sensory signals pass through successive stages, each stage transforms the representation produced by the preceding one.

- Which process changes a visual representation as it moves through processing stages?

### Chapter 5 / PDF page 79

In the example, early visual deprivation shifted cortical responses toward the open eye. This illustrates how experience shapes developing visual circuits.

- Which eye drove the affected cortical neurons in the developmental example?

### Chapter 5 / PDF page 87

Different areas in the visual hierarchy specialize in distinct aspects of a scene, such as the perception of form.

- Why do signals pass through areas with different visual functions?

### Chapter 5 / PDF page 88

Retinal ganglion cells send signals to the lateral geniculate nucleus in the thalamus. Relay cells there project to primary visual cortex, or V1.

- What lies between retinal ganglion cells and V1 on the pathway in the book?

### Chapter 6 / PDF page 93

Blind source separation recovers individual signals from a mixture without prior knowledge of the original sources.

- How does the cocktail party problem illustrate source separation?

### Chapter 6 / PDF page 94

Independent component analysis separates mixed signals by exploiting statistical independence between the underlying sources.

- What property of source signals does ICA use?

### Chapter 6 / PDF page 95

A sparse reconstruction needs only a small subset of the available components to represent an image patch.

- How many of the available components contribute to a sparse image representation?

### Chapter 6 / PDF page 96

PCA finds perpendicular directions of high variance. ICA seeks independent components, which can separate sources that remain mixed along the principal axes.

- What distinction does the two-microphone plot reveal between decorrelation and independence?

### Chapter 6 / PDF page 97

Unsupervised learning discovers patterns in the statistical relationships among observations without requiring labeled examples.

- Why might unlabeled observations be useful for discovering relationships in data?

### Chapter 6 / PDF page 99

ICA separates components of scalp recordings so that electrical artifacts from blinking or muscle activity can be distinguished from brain signals.

- What can an analyst isolate from brain activity using independent component analysis?

### Chapter 7 / PDF page 105

A partial cue activates a stored pattern. The network completes the missing parts, so the content itself serves as the retrieval key.

- Why is pattern completion a form of content-addressable recall?

### Chapter 7 / PDF page 107

In the Hebbian weight update, the learning rate scales the product of the two unit activities. A larger rate gives a larger change for the same nonzero product.

- What happens to a nonzero weight increment if the learning rate doubles and activity stays fixed?

### Chapter 7 / PDF page 110

Visible units interact with the outside world. Hidden units represent internal features that influence the network.

- What distinguishes the visible layers from hidden units?

### Chapter 7 / PDF page 113

Hebb proposed that repeated coordinated activity of two connected neurons strengthens the synapse between them.

- When should the connection between two neurons strengthen under the Hebbian rule?

### Chapter 7 / PDF page 114

Subtracting correlations produced by the network itself counters its tendency to reinforce its own patterns and ignore the training data.

- Which correlations must the learning rule discount to avoid self-reinforcement?

### Chapter 7 / PDF page 118

Successive layers learn from representations produced by earlier layers. Repeating unsupervised Boltzmann learning builds increasingly complex features.

- Which repeated operation lets a belief network learn a hierarchy of features?

### Chapter 8 / PDF page 121

A massively parallel architecture can perform many independent updates at once, reducing the number of sequential steps needed for a computation.

- Which hardware organization can execute multiple independent network updates simultaneously?

### Chapter 8 / PDF page 123

The network compares its output with a target and propagates the error backward to adjust earlier weights according to their contribution to the error.

- What information flows backward during supervised neural network training?

### Chapter 8 / PDF page 124

Backpropagation was more computationally efficient than Boltzmann machine learning in the comparison Sejnowski describes. This accelerated experimentation with multilayer networks.

- What practical advantage did backpropagation have despite the appeal of the physics behind Boltzmann machines?

### Chapter 8 / PDF page 131

With enough training examples and sufficient network capacity, learning can discover representations that work on previously unseen inputs.

- Which two resources does the author highlight when discussing representation learning?

### Chapter 9 / PDF page 142

A convolution slides a small filter across an image. Its responses at successive positions form a feature map.

- Where does a convolutional filter look for a visual feature?

### Chapter 9 / PDF page 143

Pooling combines nearby feature responses so that small changes in position have less effect on the output. The book compares this with complex cells in visual cortex.

- What does combining nearby filter outputs contribute to object recognition?

### Chapter 9 / PDF page 145

An investigator can inspect activity in every artificial unit and trace how successive layers transform the information.

- Which advantage makes a simulated network especially easy to inspect experimentally?

### Chapter 9 / PDF page 146

Some prefrontal neurons remained active after a location cue disappeared. Their sustained activity during the delay provided a possible mechanism for working memory.

- What happened to some cue-responsive neurons while the monkey waited?

### Chapter 9 / PDF page 147

The generator produces synthetic images to fool a discriminator. The discriminator learns to distinguish real images from generated ones.

- Which component of a GAN judges whether an image is real?

### Chapter 9 / PDF page 148

The convolutional network detects objects in the photograph. A recurrent network then turns that information into a sequence of words describing the scene.

- Where in the captioning pipeline does object recognition give way to language generation?

### Chapter 9 / PDF page 149

Limited computing resources and labeled data restricted early demonstrations to small problems. Researchers could not yet tell how the algorithms would scale.

- How did limited data and computing power affect early scaling experiments?

### Chapter 10 / PDF page 156

A final win or loss evaluates the whole game. It does not identify which earlier moves deserve credit or blame.

- How does delayed feedback complicate learning individual moves?

### Chapter 10 / PDF page 159

The example predicts future reward by weighting the sensory signals associated with yellow and blue flowers and adding their contributions.

- How are the two flower signals combined to estimate future reward?

### Chapter 10 / PDF page 161

TD-Gammon uses temporal difference learning, an algorithm inspired by experiments on how animals learn.

- What method links experiments with animals to a backgammon program?

### Chapter 10 / PDF page 163

Brief changes in dopamine neuron activity signal a reward prediction error, the difference between received and expected reward.

- Which neural signal reflects a mismatch between expected and actual reward?

### Chapter 10 / PDF page 165

A discount factor of zero counts only immediate reward. At one, future rewards receive equal weight regardless of delay.

- Which discount factor weights future rewards equally in the example?

### Chapter 11 / PDF page 174

After the 1987 conference, participants gathered at Keystone and organized themselves into smaller workshops to exchange ideas across fields.

- Which meeting format gave researchers a chance to discuss ideas in smaller groups?

### Chapter 11 / PDF page 177

At the 2012 Lake Tahoe meeting, Geoffrey Hinton and his students reported that deep neural networks substantially outperformed earlier approaches to image object recognition.

- When did Hinton and his students present the breakthrough described in the Lake Tahoe account?

### Chapter 11 / PDF page 179

Sejnowski groups three advances about thirty years apart: perceptrons in the 1950s, multilayer learning in the 1980s and deep learning in the 2010s.

- What developments illustrate the roughly thirty-year intervals between breakthroughs?

### Chapter 12 / PDF page 187

The robot baby responded to a person's smile by smiling back. Such interactions let researchers study cognition through reciprocal social behavior.

- Which simple feedback behavior made the robot baby interactive?

### Chapter 12 / PDF page 198

The course emphasizes that unconscious processing can continue while conscious attention is occupied by another activity.

- Why might thinking about an unrelated task leave room for progress on an earlier problem?

### Chapter 12 / PDF page 203

Improvement on a practiced task does not guarantee gains on other tasks. Sejnowski contrasts evidence of transfer in reaction-time games with more limited transfer in many specialized memory games.

- How can a person improve at a memory game without improving other cognitive skills?

### Chapter 13 / PDF page 209

A cell in the two-dimensional grid is on or off. Its next state depends on local rules involving its eight neighbors, yet repeated updates produce complex patterns such as gliders.

- Why can a grid with only local interactions display complex global behavior?

### Chapter 13 / PDF page 212

Many neurons can work in parallel during one step. This reduces the number of sequential steps, or logical depth, needed for some computations.

- Which feature of a neural system can reduce the length of a sequential computation?

### Chapter 13 / PDF page 213

A learning algorithm searches for another algorithm, represented by the trained network. Different starting states can produce different networks with similar performance.

- Which distinction separates the learning procedure from the computation it discovers?

### Chapter 14 / PDF page 220

Processing in the retina is largely analog before the ganglion cells transmit the result to the brain as all-or-none spikes.

- Which retinal cells communicate with the brain through spikes?

### Chapter 14 / PDF page 221

The physical behavior of a transistor near threshold resembles aspects of ion-channel behavior in neuronal membranes. This makes analog circuits useful for emulating neural dynamics.

- What makes analog hardware a candidate for modeling ion-channel dynamics?

### Chapter 14 / PDF page 226

An event-based vision sensor reports changes as spikes. Pixels that detect no relevant change stay silent, reducing redundant output.

- What feature of event-based vision reduces redundant information from static regions?

### Chapter 15 / PDF page 231

A phone encodes speech into bits, transmits them over communication channels and decodes the received digital signal into sound.

- Which stages of information transfer appear in the cell phone example?

### Chapter 15 / PDF page 236

Uniform signals are highly predictable. Changes across space or time provide new information, so sensory systems often emphasize changes.

- When does a sensory signal provide little new information in this example?

### Chapter 15 / PDF page 237

Higher cortical levels send predictions downward. Earlier levels pass prediction errors upward, reporting what the predictions failed to explain.

- Where do predictions and prediction errors travel in a cortical hierarchy?

### Chapter 15 / PDF page 240

Recordings during sleep spindles revealed rotating waves across the cortical surface. These spindles are associated with memory consolidation.

- Where did the electrode grid detect rotating waves associated with sleep spindles?

### Chapter 16 / PDF page 249

A limited set of pictures cannot establish that a cell responds exclusively to one person. Recording a responsive neuron also gives no reason to assume it is the only such cell.

- Which two uncertainties weaken a single-neuron interpretation of the celebrity experiment?

### Chapter 16 / PDF page 250

Several units carry overlapping information about an object. Removing one unit can leave enough information in the others to preserve recognition.

- When might deleting a responsive unit have little effect on recognition accuracy?

### Chapter 16 / PDF page 251

In the flash-lag illusion a brief flash appears behind a moving object even when they are aligned at the instant of the flash.

- Why can a flashing taillight appear out of alignment with the airplane?

### Chapter 17 / PDF page 257

Much of the brain's processing lies outside conscious awareness. Introspection therefore reveals only a small part of how the brain works.

- Which kinds of brain processes are missing from an introspective account?

### Chapter 17 / PDF page 264

The learned vectors encode a similar relationship between different countries and their capitals. The model acquired this structure without explicit labels defining a capital city.

- Which relationship emerged in the learned representation without direct supervision?

### Chapter 17 / PDF page 265

Sejnowski argues that behaviorism and cognitive science both neglected the biological brain despite their different approaches to explaining behavior.

- Why does Sejnowski think a theory of behavior should also consider neural mechanisms?

### Chapter 18 / PDF page 273

The roundworm C. elegans has a compact nervous system of 302 neurons in the example. Researchers can follow individual cells through development.

- What makes it practical to relate individual cells to development in the roundworm example?

### Chapter 18 / PDF page 276

A vehicle can use radar or lidar to probe its surroundings and navigate. Engineers can borrow a principle from bat echolocation without knowing what a bat experiences.

- What can a vehicle learn from the way a bat probes its environment?

### Chapter 18 / PDF page 279

Temporal difference learning can produce complex behavior through reinforcement. Sejnowski argues that deep learning in the human cortex adds further complexity.

- How does the book link temporal difference learning with deep learning in the cortex?

## Validation Held Cards

### Chapter 1 / PDF page 29

AlphaGo gained experience by repeatedly playing games against itself.

- In The Deep Learning Revolution, how did AlphaGo use self-play?

- Where did AlphaGo get practice games without a human opponent?

- What did repeated self-play provide for AlphaGo?

### Chapter 2 / PDF page 42

MYCIN used expert rules to identify bacteria responsible for infections.

- In The Deep Learning Revolution, what problem was MYCIN designed to solve?

- Which early expert system applied rules to identify bacteria causing infections?

- How did MYCIN use rules in diagnosis?

### Chapter 4 / PDF page 67

Simulating large networks was prohibitively slow at the time, and the author was unsure whether the equations captured the right mechanisms.

- In The Deep Learning Revolution, what two obstacles did the author encounter when simulating large networks?

- Why was faster hardware only part of the author's modeling problem?

- How did computational cost and uncertainty about equations hinder early simulations?

### Chapter 5 / PDF page 78

An oriented complex cell can respond to a preferred orientation across different positions within its receptive field.

- In The Deep Learning Revolution, how does a complex cell respond to an oriented stimulus at different locations?

- What kind of position tolerance does an oriented complex cell show?

- Which property of a stimulus can a complex cell detect across positions?

### Chapter 5 / PDF page 83

The approach separates objects from the background and uses a few distinctive features to recognize them.

- In The Deep Learning Revolution, what are the two steps of the object recognition approach described on this page?

- Why would a vision system separate an object from its background before identifying it?

- Which visual cues does the segmentation approach use to recognize an object?

### Chapter 7 / PDF page 108

The network can settle into a local energy minimum representing a good tour while a better tour exists elsewhere.

- In The Deep Learning Revolution, why can a low-energy tour still be suboptimal?

- What limits energy minimization in the traveling salesman example?

- When can a network settle on a good tour without finding the best one?

### Chapter 7 / PDF page 119

Different cortical areas develop in a gradual sequence. Their periods of greatest sensitivity to activity overlap in time.

- In The Deep Learning Revolution, how do critical periods unfold across the cortex?

- When are developing connections most sensitive to neural activity?

- What temporal pattern characterizes activity-dependent cortical development?

### Chapter 8 / PDF page 125

NETtalk learned to map written letters to speech sounds for English pronunciation.

- In The Deep Learning Revolution, what task did NETtalk learn?

- Which network learned the mapping from letters to sounds?

- How did NETtalk connect written English to speech?

### Chapter 9 / PDF page 151

Mixing inputs to a generator trained on faces produces blended images. The figure illustrates arithmetic in a learned representation.

- In The Deep Learning Revolution, what does the face-blending example illustrate about GAN inputs?

- How can a generator produce a blend of learned facial characteristics?

- Which operation on a face generator's inputs is illustrated in Figure 9.6?

### Chapter 13 / PDF page 214

The search begins with a desired computation and looks for a dendritic structure that lets a model neuron perform it.

- In The Deep Learning Revolution, what is the objective of searching possible dendritic trees?

- How does a desired function constrain the search for a neuron model?

- Which part of the model neuron varies in this computational search?

### Chapter 15 / PDF page 241

An operating system handles hardware details for applications. Users can work with programs without having to manage each underlying operation.

- In The Deep Learning Revolution, how do operating systems separate users from hardware details?

- What does the operating system handle when a person uses an application?

- Which software layer hides the machinery behind a word processor?

### Chapter 16 / PDF page 247

During binocular rivalry, primary visual neurons can respond to either input regardless of awareness. Many higher-level neurons track the image currently perceived.

- In The Deep Learning Revolution, how do cortical responses differ across levels during binocular rivalry?

- Which visual neurons more closely follow the consciously perceived image?

- Why does activity in primary visual cortex alone fail to identify the current percept?