# AI and Machine Learning for Coders

## Train New

**PDF p. 27 · In AI and Machine Learning for Coders, what limits traditional rule-based programming?**

The programmer must be able to specify rules that map inputs to answers. Some tasks have no obvious rules.

**PDF p. 27 · When is writing explicit rules difficult for a programmer?**

The programmer must be able to specify rules that map inputs to answers. Some tasks have no obvious rules.

**PDF p. 51 · In AI and Machine Learning for Coders, what does the built-in Fashion MNIST loader handle?**

Keras handles downloading the 70,000 images and separating the training and test sets.

**PDF p. 51 · How does Keras simplify loading Fashion MNIST?**

Keras handles downloading the 70,000 images and separating the training and test sets.

**PDF p. 66 · In AI and Machine Learning for Coders, why use convolutions for horses and humans?**

Convolutions detect distinctive features even when the subject appears away from the center.

**PDF p. 66 · How can a CNN identify an off-center horse?**

Convolutions detect distinctive features even when the subject appears away from the center.

**PDF p. 96 · In AI and Machine Learning for Coders, how does the horses_or_humans example batch training data?**

The pipeline shuffles with a buffer of 100 examples and forms batches of 10.

**PDF p. 96 · What does shuffle(100).batch(10) do in TensorFlow?**

The pipeline shuffles with a buffer of 100 examples and forms batches of 10.

**PDF p. 111 · In AI and Machine Learning for Coders, why do today and today? share a token index?**

The tokenizer filters out the question mark, so both forms map to the same word index.

**PDF p. 111 · How does the Keras tokenizer handle the question mark in today?**

The tokenizer filters out the question mark, so both forms map to the same word index.

**PDF p. 141 · In AI and Machine Learning for Coders, what happens to validation loss after adding dropout in Figure 6-15?**

Validation loss still rises over time, although less sharply than before dropout.

**PDF p. 141 · How does dropout change the loss trend in Figure 6-15?**

Validation loss still rises over time, although less sharply than before dropout.

**PDF p. 186 · In AI and Machine Learning for Coders, why can a character model predict line breaks?**

Character encoding includes punctuation and line breaks as characters the model can predict.

**PDF p. 186 · What formatting can a character-level RNN learn to generate?**

Character encoding includes punctuation and line breaks as characters the model can predict.

**PDF p. 201 · In AI and Machine Learning for Coders, how does the noise function generate a time series of random values?**

It draws one standard normal sample per time step and scales each sample by noise_level.

**PDF p. 201 · What does noise_level control in the synthetic series?**

It draws one standard normal sample per time step and scales each sample by noise_level.

**PDF p. 216 · In AI and Machine Learning for Coders, how does a one-dimensional convolution process a sequence?**

The filter slides along the sequence and computes a new value at each position it visits.

**PDF p. 216 · What happens as a convolution filter strides along a number sequence?**

The filter slides along the sequence and computes a new value at each position it visits.

**PDF p. 246 · In AI and Machine Learning for Coders, where does the TensorFlow Lite dogs versus cats walkthrough get its pretrained model?**

The example uses a model from TensorFlow Hub for transfer learning on dogs versus cats, then converts the classifier to TensorFlow Lite.

**PDF p. 246 · How does the dogs versus cats Lite walkthrough reuse a model?**

The example uses a model from TensorFlow Hub for transfer learning on dogs versus cats, then converts the classifier to TensorFlow Lite.

**PDF p. 306 · In AI and Machine Learning for Coders, why use a sprite sheet for MNIST in TensorFlow.js?**

A sprite sheet packs many images into one image so the browser can fetch them together.

**PDF p. 306 · How can a browser load MNIST images without individual downloads?**

A sprite sheet packs many images into one image so the browser can fetch them together.

**PDF p. 351 · In AI and Machine Learning for Coders, how does TensorFlow Serving provide predictions to clients?**

TensorFlow Serving exposes an API that accepts input, runs the model on a server and returns predictions.

**PDF p. 351 · Where does inference run with TensorFlow Serving?**

TensorFlow Serving exposes an API that accepts input, runs the model on a server and returns predictions.

## Validation Paraphrases

**PDF p. 27 · Why might conventional programming struggle with a classification task?**

The programmer must be able to specify rules that map inputs to answers. Some tasks have no obvious rules.

**PDF p. 51 · Which preparation steps does the Fashion MNIST loader save?**

Keras handles downloading the 70,000 images and separating the training and test sets.

**PDF p. 66 · What helps locate features when a person is not centered?**

Convolutions detect distinctive features even when the subject appears away from the center.

**PDF p. 96 · Which number controls batch size in shuffle(100).batch(10)?**

The pipeline shuffles with a buffer of 100 examples and forms batches of 10.

**PDF p. 111 · What keeps today? from becoming a separate vocabulary entry?**

The tokenizer filters out the question mark, so both forms map to the same word index.

**PDF p. 141 · Why is the trend in Figure 6-15 still concerning?**

Validation loss still rises over time, although less sharply than before dropout.

**PDF p. 186 · How can a text generator learn where to put newlines?**

Character encoding includes punctuation and line breaks as characters the model can predict.

**PDF p. 201 · Which operation sets the scale of the Gaussian noise?**

It draws one standard normal sample per time step and scales each sample by noise_level.

**PDF p. 216 · Where does a 1D filter compute successive outputs?**

The filter slides along the sequence and computes a new value at each position it visits.

**PDF p. 246 · Which model source is used for transfer learning before Lite conversion?**

The example uses a model from TensorFlow Hub for transfer learning on dogs versus cats, then converts the classifier to TensorFlow Lite.

**PDF p. 306 · What is an MNIST sprite sheet?**

A sprite sheet packs many images into one image so the browser can fetch them together.

**PDF p. 351 · What does TensorFlow Serving expose to applications?**

TensorFlow Serving exposes an API that accepts input, runs the model on a server and returns predictions.

## Validation Held Cards

**PDF p. 81 · In AI and Machine Learning for Coders, where does Moroney cut the pretrained Inception network?**

The author freezes Inception and takes the compact 7 by 7 feature maps from mixed7.

**PDF p. 81 · Which Inception layer supplies compact features for transfer learning?**

The author freezes Inception and takes the compact 7 by 7 feature maps from mixed7.

**PDF p. 81 · How does Moroney reuse Inception without updating its weights?**

The author freezes Inception and takes the compact 7 by 7 feature maps from mixed7.

**PDF p. 156 · In AI and Machine Learning for Coders, how does a bidirectional LSTM use sentence context?**

A bidirectional LSTM combines forward and backward outputs at each step to use context from both sides.

**PDF p. 156 · Which directions contribute to a bidirectional LSTM output?**

A bidirectional LSTM combines forward and backward outputs at each step to use context from both sides.

**PDF p. 156 · Where does a bidirectional LSTM get context for a word?**

A bidirectional LSTM combines forward and backward outputs at each step to use context from both sides.

**PDF p. 231 · In AI and Machine Learning for Coders, how does recurrent dropout differ from input dropout?**

Ordinary dropout randomly drops inputs. Recurrent dropout drops values passed between time steps.

**PDF p. 231 · Which signals does recurrent dropout affect?**

Ordinary dropout randomly drops inputs. Recurrent dropout drops values passed between time steps.

**PDF p. 231 · What gets dropped from the recurrent connections of an RNN?**

Ordinary dropout randomly drops inputs. Recurrent dropout drops values passed between time steps.

**PDF p. 5 · In AI and Machine Learning for Coders, who wrote AI and Machine Learning for Coders?**

Laurence Moroney wrote AI and Machine Learning for Coders.

**PDF p. 5 · Which author wrote AI and Machine Learning for Coders?**

Laurence Moroney wrote AI and Machine Learning for Coders.

**PDF p. 5 · What is the name of the author of AI and Machine Learning for Coders?**

Laurence Moroney wrote AI and Machine Learning for Coders.