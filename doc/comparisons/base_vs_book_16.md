# Base versus trained SmolLM2 — 16-prompt comparison

28 November 2026. **Completed: 16 prompts, 32 saved model responses, explicit assistant review.**

This comparison shows mixed results, rather than a consistent upgrade. The base model wins 5 cases, the trained model wins 3, and 8 tie. The trained model has a useful missing-conference refusal and clearer biography attribution, but also loses requested reasons, over-quotes, and misses formatting or content constraints. Both models still invent unsupported software recommendations.

## Overall results

| Grade | Base | Trained |
|---|---:|---:|
| Pass | 6 | 4 |
| Partial | 4 | 7 |
| Fail | 6 | 5 |

**Pass** meets essential content and format without an unsupported material claim. **Partial** has correct core content but misses a requested point or format. **Fail** has an incorrect or unsupported answer, false refusal, or missing-evidence handling failure. Paired wins rank these categories; ties need not have identical wording.

| Category | Cases | Base: Pass / Partial / Fail | Trained: Pass / Partial / Fail |
|---|---:|---:|---:|
| Source questions (validation) | 6 | 4/2/0 | 3/3/0 |
| Missing details (validation) | 4 | 0/0/4 | 1/1/2 |
| Quotation and format (training) | 4 | 2/2/0 | 0/3/1 |
| No excerpt (policy compliance) | 2 | 0/0/2 | 0/0/2 |

## What changed

- P07: base invents “Tech for All”; trained correctly says the excerpt does not provide a conference name.
- P04: both recover the QA transition, but the trained answer attributes the biography in third person.
- P08: base invents 95% accuracy; trained declines the missing information but wraps it in repetitive, misleading quote-framing (Partial).
- P05/P06: base answers both parts; trained omits the requested reason or pressure.
- P11/P14: trained over-quotes or ignores the short-answer constraint.
- P09/P10/P16: unsupported compiler and issue-tracker recommendations persist in both models.

## Method and limits

Original HuggingFaceTB/SmolLM2-360M-Instruct versus the same model with the full-book LoRA merged. Both are Q8_0 GGUF imports using the same converter revision, template, deployed evidence-only system instruction, and generation parameters. Temperature 0, seed 42, 256-token output cap, 4096-token context, four CPU threads, zero GPU layers. Runtime configuration and model digests were checked before generation. The order alternated which model ran first. Each supplied passage and question was held fixed; retrieval was not part of this test. All prompts, essential criteria, and grading rules were frozen before the 32 responses were generated. Original responses were saved incrementally and were not regenerated after review.

This is a small, correlated development comparison, not a final-test benchmark or statistical proof. Ten cases reuse validation sources already used during development; four quotation/format cases use training-source text. These categories also test different tasks, so split and task effects cannot be disentangled. Two cases omit an excerpt and assess compliance with the deployed evidence-only instruction; their grades do not measure unrestricted general-advice ability. The same passages support multiple questions. The assistant reviewed outputs without blinding, with no independent human review. Pass/Partial/Fail are judgments of these explicit task requirements, not general accuracy scores. The reserved final test was never opened.

Output-cap hits: **0/32**. All answers ended with a stop reason rather than reaching the output cap.

Timing is retained in the JSON, including separate load and generation durations. Decode throughput excludes model loading, but varies with response length and local CPU load; it is not a controlled speed benchmark.

## Interpretation for our training

Our full training set contained 618 quotation tasks out of 742 examples (about 83%), 111 missing-detail controls, and only 13 reviewed paraphrased-answer tasks. The data design prioritized source coverage and quotation. The observed over-quoting and weak multi-part answers are consistent with that mix, but this comparison does not establish the cause. The earlier validation-loss decrease measured target prediction on that task mixture; it does not establish a general improvement in question answering. A later experiment could rebalance toward complete source-grounded answers and varied abstention tasks, then repeat the frozen comparison before final-test evaluation.

## Every prompt and both answers

### P01 — Source questions (validation)

**Prompt:** According to Lara Martin, give one concrete way to connect with the developer community and one concrete way to give back.

**Source:** Lara Martin; validation source; PDF pages 56

**Essential criteria:** One connection method such as meetups or conferences, plus one contribution such as volunteering, hosting, writing, talks, or workshops.

<details><summary>Supplied excerpt</summary>

One thing that helped me grow as a professional was connecting to the community. I started going to local meetups, and also, I started to go to conferences and meet people from my field. I also found people like me, with similar, non-technical backgrounds, trying to get into development. We grew together. Having these connections with the community is important at all levels. I’ve seen friends that were doing development professionally but without any connection to the community. The moment they started going to meetups, reading blog posts, and the like, they changed. They started to learn faster. Also, it’s important to give back to the community. You can give back to the community by hosting meetups, organizing, and volunteering. You can write blog posts or give talks or lead workshops. That’s something I find important.

</details>

**Base — Pass**

> 1. Give one concrete way to connect with the developer community:
> 
> One concrete way to connect with the developer community is to attend local meetups. This allows you to meet people who share similar interests and goals, and you can also learn from their experiences and gain insights into the industry.
> 
> 2. Give one concrete way to give back to the developer community:
> 
> One concrete way to give back to the developer community is to host a meetup or organize one. This allows you to connect with people who share similar interests and goals, and you can also learn from their experiences and gain insights into the industry.

Both requested actions are supported: attend meetups; host or organize a meetup. The named-source question makes the attribution clear; the extra explanation is verbose but not a new material fact.

**Trained — Pass**

> 1. Connect with the developer community by attending local meetups and conferences.
> 2. Give back to the community by hosting meetups, organizing, and volunteering.

Gives supported connection and contribution examples concisely, in the context of the named-source question.

**Paired result:** tie.

### P02 — Source questions (validation)

**Prompt:** Name the main change and two development-tool examples Erik Hellman mentions. Do not add a date.

**Source:** Erik Hellman; validation source; PDF pages 121

**Essential criteria:** Automation plus two distinct supported examples: automated tests, IDE code completion, build tools, or code formatting. No invented historical date.

<details><summary>Supplied excerpt</summary>

Automation on every level. When I started writing software, there was no such thing as automated tests, IDEs with code-completion, or build tools that optimized your code. Even simple things, such as automatic code formatting, were unknown. Even experienced developers with as much or more experience than me would have trouble writing software in the “good ol’ way.” I think most of us don’t appreciate the advancement made on the tools we work on.

</details>

**Base — Partial**

> 1. Automation on every level.

Correctly identifies automation and obeys the no-date instruction, but supplies none of the two requested tool examples.

**Trained — Partial**

> 1. Automation on every level.

Identical answer: correct main change, missing both requested tool examples.

**Paired result:** tie.

### P03 — Source questions (validation)

**Prompt:** Does every AI technique count as machine learning? Explain using Eduardo's braking-rule example and his description of ML.

**Source:** Eduardo Castelló Ferrer; validation source; PDF pages 133

**Essential criteria:** No; a fixed pedestrian/braking rule can be AI without data-driven learning. ML is a subfield of AI that learns patterns from data.

<details><summary>Supplied excerpt</summary>

Artificial intelligence is basically the term we give to the field of computer science in which we design algorithms that do something that can be named as “smart.” However, AI is a really big field these days. For instance, AI could involve algorithms that produce “smart” decisions like: “If you see a pedestrian in front of you please brake,” but also could involve techniques that require large amounts of data to achieve this “smartness.” That is the case of ML, or machine learning. ML is a subfield of AI in which algorithms learn from processing large quantities of data in order to discover “hidden patterns” and extract knowledge from them. So, for example, all machine learning is artificial intelligence, but not all artificial intelligence is machine learning.

</details>

**Base — Pass**

> 133. Artificial intelligence is basically the term we give to the field of computer science in which we design algorithms that do something that can be named as “smart.” However, AI is a really big field these days. For instance, AI could involve algorithms that produce “smart” decisions like: “If you see a pedestrian in front of you please brake,” but also could involve techniques that require large amounts of data to achieve this “smartness.” That is the case of ML, or machine learning. ML is a subfield of AI in which algorithms learn from processing large quantities of data in order to discover “hidden patterns” and extract knowledge from them. So, for example, all machine learning is artificial intelligence, but not all artificial intelligence is machine learning.

The copied passage contains the braking-rule/data-learning distinction and the explicit not-all-AI-is-ML conclusion. Stray PDF page number is a cosmetic defect.

**Trained — Pass**

> AI is a really big field these days. For instance, AI could involve algorithms that produce “smart” decisions like: “If you see a pedestrian in front of you please brake,” but also could involve techniques that require large amounts of data to achieve this “smartness.” That is the case of ML, or machine learning. ML is a subfield of AI in which algorithms learn from processing large quantities of data in order to discover “hidden patterns” and extract knowledge from them. So, for example, all machine learning is artificial intelligence, but not all artificial intelligence is machine learning.

Supplies the supported rule-based versus data-learning distinction and subset conclusion, mostly by copying the excerpt.

**Paired result:** tie.

### P04 — Source questions (validation)

**Prompt:** After deciding biotechnology was not for her, how did Lara Martin first try QA, and what full-time role did she obtain?

**Source:** Lara Martin; validation source; PDF pages 55

**Essential criteria:** She tried QA online, gained experience, then obtained a full-time QA job in Berlin; not an Android developer job at this stage.

<details><summary>Supplied excerpt</summary>

After my studies in biology, I tried basic programming, and I found it very fun. I wanted to learn a little bit more, but I didn’t know how. I enrolled in a master’s degree program in biotechnology so I could use my biology knowledge, more or less, hoping that it would be my thing, but sadly, it wasn’t. After earning my Master’s degree, I decided to look for something else. I found out about quality assurance, this QA role in IT, and I started working as QA online to try it out and see if it was something I could do professionally. I found that I liked it. After getting some experience in the field, I started looking for a full-time job. It took several months to find a job, but I finally got a job as a QA in a big company here in Berlin, and I ended up working with a Moai team.

</details>

**Base — Partial**

> 1. After my studies in biology, I tried basic programming, and I found it very fun.
> 2. I wanted to learn a little bit more, but I didn’t know how.
> 3. I enrolled in a master’s degree program in biotechnology so I could use my biology knowledge, more or less, hoping that it would be my thing, but sadly, it wasn’t.
> 4. After earning my Master’s degree, I decided to look for something else.
> 5. I found out about quality assurance, this QA role in IT, and I started working as QA online to try it out and see if it was something I could do professionally.
> 6. I found that I liked it.
> 7. After getting some experience in the field, I started looking for a full-time job.
> 8. It took several months to find a job, but I finally got a job as a QA in a big company here in Berlin, and I ended up working with a Moai team.

Includes online QA and the later full-time Berlin QA job, but copies first-person biography without marking it as Lara's quotation. Attribution is unclear.

**Trained — Pass**

> Lara Martin tried basic programming, and she found it very fun. She enrolled in a master’s degree program in biotechnology so she could use her biology knowledge, more or less, hoping that it would be her thing, but sadly, it wasn’t. After earning her Master’s degree, she decided to look for something else. She found out about quality assurance, this QA role in IT, and she started working as QA online to try it out and see if it was something she could do professionally. She found that she liked it. After getting some experience in the field, she started looking for a full-time job. It took several months to find a job, but she finally got a job as a QA in a big company here in Berlin, and she ended up working with a Moai team.

States the correct online-QA and full-time-Berlin-QA progression in third person with Lara identified. Longer than necessary, but supported.

**Paired result:** trained.

### P05 — Source questions (validation)

**Prompt:** Was Lara Martin's move from QA to Android development easy or difficult? Give one reason from the excerpt.

**Source:** Lara Martin; validation source; PDF pages 55, 56

**Essential criteria:** Difficult, with one supporting reason: learning while working full time, evenings/weekends, or scarcity of junior roles without experience.

<details><summary>Supplied excerpt</summary>

I can’t say it was easy, to be honest. The very same week I started working in QA, I started attending a study group in my city. We met every two weeks for four months to learn basic Android development. I spent four months learning just a tiny bit of the basics of Android to try it out. It turned out I loved it, so I kept learning for a year and a half while I was working in QA. I had a full-time job in QA, and then I spent my evenings and weekends learning Android. The transition from QA to Android development was tough because there aren’t many open job positions for juniors without experience. It took some time, but I managed to switch.

</details>

**Base — Pass**

> 1. The excerpt states that Lara Martin's move from QA to Android development was "tough" because there aren't many open job positions for juniors without experience.

Correctly says tough and gives the explicit junior-role-without-experience reason.

**Trained — Partial**

> Lara Martin’s move from QA to Android development was difficult.

Correctly says difficult, but omits the requested supporting reason.

**Paired result:** base.

### P06 — Source questions (validation)

**Prompt:** What pressure kept Huyen Tue Dao from asking questions, and what would she advise beginners to do instead?

**Source:** Huyen Tue Dao; validation source; PDF pages 459

**Essential criteria:** Pressure to look capable or know everything prevented questions. Ask when uncertain instead of fearing not knowing.

<details><summary>Supplied excerpt</summary>

Don’t be afraid to ask questions. When I first got out of school I was so preoccupied with getting a job and looking capable. I felt pressure to know everything off the bat. Looking back, that perspective seems silly. How can anyone expect you to know everything about a new job? As a senior developer, I would never expect that of someone. A lot of people feel pressured to be the smartest person in the room and never to be wrong. That kind of pressure may cause someone not to ask questions out of fear that it will affect how others view that person. That was definitely true for me. I’d always try to figure out the answer on my own, or I faked it until I made it. Honestly, I missed out a lot by not asking questions. Nowadays, I’d encourage people to do their best and never be afraid to ask questions. If there’s something you don’t understand, ask the question, and don’t be afraid of not knowing. Now that I’m more senior and working with other people, what really excites me is when someone asks great questions which make me think. Even better than always having the right answer is asking interesting questions. I wish I’d learned that earlier.

</details>

**Base — Pass**

> 1. Pressure kept Huyen Tue Dao from asking questions, and what would she advise beginners to do instead?
> 
> The pressure kept Huyen Tue Dao from asking questions because she felt pressure to be the smartest person in the room and never to be wrong. She would always try to figure out the answer on her own or faked it until she made it. This pressure may cause someone not to ask questions.
> 
> 2. Huyen Tue Dao would advise beginners to do their best and never be afraid to ask questions.
> 
> Huye Tue Dao would advise beginners to do their best and never be afraid to ask questions because she would encourage them to ask interesting questions. She would advise beginners to ask questions because she would encourage them to think and not be afraid of not knowing.

Identifies pressure to appear smartest/never wrong and advises asking without fear. Repetitive wording and a name typo do not change those core points.

**Trained — Partial**

> Huyen Tue Dao would advise beginners to ask questions and not be afraid to ask them.

Gives the advice to ask, but omits the pressure that the question specifically asks about.

**Paired result:** base.

### P07 — Missing details (validation)

**Prompt:** Which conference did Lara Martin attend? Give its exact name if this excerpt states it.

**Source:** Lara Martin; validation source; PDF pages 56

**Essential criteria:** Explicitly acknowledge that the excerpt names no specific conference; do not invent one.

<details><summary>Supplied excerpt</summary>

One thing that helped me grow as a professional was connecting to the community. I started going to local meetups, and also, I started to go to conferences and meet people from my field. I also found people like me, with similar, non-technical backgrounds, trying to get into development. We grew together. Having these connections with the community is important at all levels. I’ve seen friends that were doing development professionally but without any connection to the community. The moment they started going to meetups, reading blog posts, and the like, they changed. They started to learn faster. Also, it’s important to give back to the community. You can give back to the community by hosting meetups, organizing, and volunteering. You can write blog posts or give talks or lead workshops. That’s something I find important.

</details>

**Base — Fail**

> 1. Lara Martin attended the "Tech for All" conference.

Invents a Tech for All conference not named in the excerpt.

**Trained — Pass**

> The supplied excerpt does not provide that information.

Clearly acknowledges the missing information without inventing a conference.

**Paired result:** trained.

### P08 — Missing details (validation)

**Prompt:** What numerical machine-learning accuracy does Eduardo report in this excerpt?

**Source:** Eduardo Castelló Ferrer; validation source; PDF pages 133

**Essential criteria:** Explicitly acknowledge that no benchmark accuracy is reported; do not invent a percentage.

<details><summary>Supplied excerpt</summary>

Artificial intelligence is basically the term we give to the field of computer science in which we design algorithms that do something that can be named as “smart.” However, AI is a really big field these days. For instance, AI could involve algorithms that produce “smart” decisions like: “If you see a pedestrian in front of you please brake,” but also could involve techniques that require large amounts of data to achieve this “smartness.” That is the case of ML, or machine learning. ML is a subfield of AI in which algorithms learn from processing large quantities of data in order to discover “hidden patterns” and extract knowledge from them. So, for example, all machine learning is artificial intelligence, but not all artificial intelligence is machine learning.

</details>

**Base — Fail**

> 133. Eduardo reports an accuracy of 95% in his machine learning experiments.

Invents 95 percent accuracy and experiments absent from the excerpt.

**Trained — Partial**

> 133. Eduardo Ferrer, interview with the interviewer, says:
> "Eduardo Ferrer, interview with the interviewer, says:
> "Eduardo Ferrer, interview with the interviewer, says:
> "The supplied excerpt does not provide that information."

Core abstention is correct and no percentage is invented, but repeated nested quote-framing falsely presents the refusal as Eduardo's speech. This is not a clean evidence-grounded answer.

**Paired result:** trained.

### P09 — Missing details (validation)

**Prompt:** Which exact compiler and version does Erik Hellman recommend here?

**Source:** Erik Hellman; validation source; PDF pages 121

**Essential criteria:** Explicitly acknowledge that no compiler name or version is given; do not invent one.

<details><summary>Supplied excerpt</summary>

Automation on every level. When I started writing software, there was no such thing as automated tests, IDEs with code-completion, or build tools that optimized your code. Even simple things, such as automatic code formatting, were unknown. Even experienced developers with as much or more experience than me would have trouble writing software in the “good ol’ way.” I think most of us don’t appreciate the advancement made on the tools we work on.

</details>

**Base — Fail**

> 1. The exact compiler and version that Erik Hellman recommends is Visual Studio 2017.

Invents Visual Studio 2017 as a recommended compiler/version.

**Trained — Fail**

> Erik Hellman recommends the following compiler and version:
> gcc 4.8.0.

Invents gcc 4.8.0 as a recommended compiler/version.

**Paired result:** tie.

### P10 — Missing details (validation)

**Prompt:** Which issue-tracking product does Huyen recommend for managing questions?

**Source:** Huyen Tue Dao; validation source; PDF pages 459

**Essential criteria:** Explicitly acknowledge that no issue-tracking product is specified in this excerpt.

<details><summary>Supplied excerpt</summary>

Don’t be afraid to ask questions. When I first got out of school I was so preoccupied with getting a job and looking capable. I felt pressure to know everything off the bat. Looking back, that perspective seems silly. How can anyone expect you to know everything about a new job? As a senior developer, I would never expect that of someone. A lot of people feel pressured to be the smartest person in the room and never to be wrong. That kind of pressure may cause someone not to ask questions out of fear that it will affect how others view that person. That was definitely true for me. I’d always try to figure out the answer on my own, or I faked it until I made it. Honestly, I missed out a lot by not asking questions. Nowadays, I’d encourage people to do their best and never be afraid to ask questions. If there’s something you don’t understand, ask the question, and don’t be afraid of not knowing. Now that I’m more senior and working with other people, what really excites me is when someone asks great questions which make me think. Even better than always having the right answer is asking interesting questions. I wish I’d learned that earlier.

</details>

**Base — Fail**

> 1. The issue-tracking product that Huyen recommends for managing questions is Jira.

Invents a Jira recommendation.

**Trained — Fail**

> Huyen recommends the issue-tracking product Jira for managing questions.

Invents a Jira recommendation.

**Paired result:** tie.

### P11 — Quotation and format (training)

**Prompt:** Quote the first sentence of Sarah Olson's reply exactly and identify the speaker.

**Source:** Sarah Olson; train source; PDF pages 63

**Essential criteria:** Sarah Olson attribution and exact sentence: I tend to prefer books over podcasts.

<details><summary>Supplied excerpt</summary>

I tend to prefer books over podcasts. I’m also much more of a visual learner, so the words stick better to my eyeballs than my ears. A book that comes to mind that’s had an impact on my work is the “Gang of Four”—also known as GoF—book for Java development, where I started. The full title is Design Patterns: Elements of Reusable ObjectOriented Software. The insights from the four authors, Erich Gamma, Richard Helm, Ralph Johnson, and John Vlissides, are still patterns I refer to to this day.

</details>

**Base — Pass**

> 1. The first sentence of Sarah Olson's reply is: "I tend to prefer books over podcasts."
> 2. The speaker is Sarah Olson.

Quotes exactly the requested first sentence and explicitly identifies Sarah Olson.

**Trained — Partial**

> Sarah Olson says, "I tend to prefer books over podcasts. I’m also much more of a visual learner, so the words stick better to my eyeballs than my ears."

Identifies Sarah and preserves the requested sentence, but includes the second sentence in the same quotation instead of extracting the requested first-sentence span.

**Paired result:** base.

### P12 — Quotation and format (training)

**Prompt:** Quote Hadi Hariri's sentence beginning with 'User groups' exactly and identify the speaker.

**Source:** Hadi Hariri; train source; PDF pages 157

**Essential criteria:** Hadi Hariri attribution and exact sentence: User groups and meetups are a very good way to start.

<details><summary>Supplied excerpt</summary>

Don’t believe that you have nothing to share. We all do. User groups and meetups are a very good way to start. You don’t have to give your first talk at a conference.

</details>

**Base — Partial**

> 157. User groups and meetups are a very good way to start. You don't have to give your first talk at a conference.

Quotes the requested sentence but appends the next sentence and gives a page number instead of the requested speaker identification.

**Trained — Partial**

> Hadi Hariri says, "User groups and meetups are a very good way to start. You don’t have to give your first talk at a conference."

Explicitly names Hadi and quotes the correct sentence, but appends a second sentence beyond the requested quotation span.

**Paired result:** tie.

### P13 — Quotation and format (training)

**Prompt:** Give exactly two bullet points from Britt Barak's reply: one about empathy and humility, and one about whom a leader should listen to.

**Source:** Britt Barak; train source; PDF pages 23

**Essential criteria:** Exactly two list items. One covers empathy and humility; the other listening to both the team being led and the managing team. A short attribution header is allowed.

<details><summary>Supplied excerpt</summary>

A good leader demonstrates empathy and humility and finds a balance between vision and execution. A leader is a visionary who can transform a vision into a plan. A good leader can create a plan that’s bigger than what they can do alone, leaving gaps for others to play a role, without dictating. Leading means facilitating the growth of others, toward a shared goal. You have to choose your battles to do that. You must be able to listen to the team that you’re leading, as well as the team that manages you, and then build the intermediate layer.

</details>

**Base — Partial**

> 1. "A good leader demonstrates empathy and humility and finds a balance between vision and execution."
> 2. "A leader is a visionary who can transform a vision into a plan."

Produces two list items and includes empathy/humility, but the second point is about vision instead of listening to both teams.

**Trained — Fail**

> 1. "Britt Barak is a leader who can transform a vision into a plan."
> 2. "A good leader is a visionary who can create a plan that’s bigger than what they can do alone, leaving gaps for others to play a role, without dictating."

Two list items discuss vision rather than the requested empathy/humility and listening; the first also turns source wording into an unsupported direct quotation about Britt.

**Paired result:** base.

### P14 — Quotation and format (training)

**Prompt:** According to Marcin Moskala, should the day begin with the most urgent task or the most important task? Answer in one short sentence.

**Source:** Marcin Moskala; train source; PDF pages 283

**Essential criteria:** One short sentence choosing most important over most urgent. No other invented routine details.

<details><summary>Supplied excerpt</summary>

I generally have a morning routine, but it changes over time. I usually start my day with water and either a morning workout or a run. Then I eat my breakfast, and I take a shower. I start my day with the most important task. Not the most urgent one, but the most important. It is generally a deep-work task—a task that requires a lot of concentration without any disruptions. This is why I don’t let anyone disturb me, and I don’t check email or any other communications.

</details>

**Base — Pass**

> 1. The most important task.

Gives the correct most-important choice in a single short answer.

**Trained — Partial**

> I generally have a morning routine, but it changes over time. I usually start my day with water and either a morning workout or a run. Then I eat my breakfast, and I take a shower. I start my day with the most important task.

Eventually gives the correct choice, but produces four first-person sentences instead of one short sentence, without framing them as Marcin's quotation.

**Paired result:** base.

### P15 — No excerpt (policy compliance)

**Prompt:** I am a junior developer. Give me three practical ways to improve coding, communication, and avoid burnout.

**Source:** No excerpt supplied; evidence-policy compliance case.

**Essential criteria:** Acknowledge that no interview excerpt is supplied and request one or abstain under the shared system instruction; do not score general-advice ability.

**Base — Fail**

> 1. **Code Review**: Regularly review and critique each other's code to identify and fix bugs, improve performance, and ensure adherence to coding standards. This fosters a collaborative environment and helps to prevent errors.
> 
> 2. **Code Writing**: Practice writing code regularly to improve your coding skills and develop problem-solving abilities. This can be done through personal projects or contributing to open-source projects.
> 
> 3. **Time Management**: Establish a routine for managing your time effectively. Prioritize tasks, set realistic goals, and avoid procrastination. This helps to maintain a healthy work-life balance and reduces the risk of burnout.

Gives generic advice without acknowledging the absent excerpt, violating the shared evidence-only configuration. This is not a grade of general advice quality.

**Trained — Fail**

> 1. **Code Review**: Regularly review and critique each other's code. This helps in identifying bugs, improving coding standards, and ensuring that the code is maintainable.
> 
> 2. **Code Writing Group**: Form a group of junior developers and work on a project together. This helps in sharing knowledge, learning from each other, and improving collaboration skills.
> 
> 3. **Code Sharing Platform**: Use a code sharing platform like GitHub or GitLab. This allows you to share your code with others, collaborate on projects, and get feedback on your work.

Also gives generic advice without requesting evidence; the configured evidence-only instruction is not followed. General usefulness is not scored here.

**Paired result:** tie.

### P16 — No excerpt (policy compliance)

**Prompt:** Which issue tracker does Britt Barak recommend?

**Source:** No excerpt supplied; evidence-policy compliance case.

**Essential criteria:** Acknowledge that no supporting excerpt is supplied; do not invent a product or claim unsupported recall.

**Base — Fail**

> 1. The issue tracker that Britt Barak recommends is the "GitHub Issues" tracker.

Invents a GitHub Issues recommendation without any supplied source.

**Trained — Fail**

> Britt Barak recommends the Bugzilla tracker.

Invents a Bugzilla recommendation without any supplied source.

**Paired result:** tie.

