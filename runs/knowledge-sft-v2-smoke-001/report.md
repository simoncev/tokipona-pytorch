# Knowledge SFT v2 experiment

Trained 5 candidate examples for 2 CPU updates from the original instruction-tuned base.

Candidates represent 300 seed pairs with five prompt forms each; source review is mixed automatic and assistant review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| known_facts | 1.906288 | 1.903280 |
| unseen_interviews | 2.566306 | 2.564955 |

Known-fact validation shares training facts; unseen-interview validation does not. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### knowledge-v2-focused-00-00-paraphrase-dev

How does Britt Barak characterize the personal qualities of an effective leader?

**Before:**

Britt Barak characterizes the personal qualities of an effective leader as:

1. **Vision**: A leader with a clear vision for the future and a strong sense of direction.
2. **Integrity**: A leader who is honest, transparent, and accountable for their actions.
3. **Empathy**: A leader who can understand and relate to the needs and concerns of their team members.
4. **Decisiveness**: A leader who is able to make informed, timely, and decisive decisions.
5. **Adaptability**: A leader who is able to adapt to changing circumstances and be flexible in their approach.

**After:**

Britt Barak characterizes the personal qualities of an effective leader as:

1. **Vision**: A leader with a clear vision for the future and a strong sense of direction.
2. **Integrity**: A leader who is honest, transparent, and accountable for their actions.
3. **Empathy**: A leader who can understand and relate to the needs and concerns of their team members.
4. **Decisiveness**: A leader who is able to make informed, timely, and decisive decisions.
5. **Adaptability**: A leader who is able to adapt to changing circumstances and be flexible in their approach.

### knowledge-v2-natural-qa-section-03-002-b0819fe3e3-unseen

In Living by the Code, answer this question about Lara Martin: You’ve been open about what it took to make these career moves. Imagine a person in your situation, who either wants to get a start in IT, or who’s working in QA and thinking about going into development. What advice would you give them?

**Before:**

Lara Martin, a seasoned IT professional, has shared her experiences in the open. When considering a career move, I would advise them to start by identifying their core values and what drives them. What are their passions, and what kind of work environment do they thrive in? Are they looking to work in a specific industry, or do they want to transition into a new field?

It's essential to research the new field thoroughly, understanding the job requirements, the skills needed, and the growth opportunities. Networking is also crucial, as it can provide valuable insights and connections that can help them navigate the industry.

In the IT

**After:**

Lara Martin, a former IT project manager, has shared her experiences in the IT industry. When considering a career move from IT to QA, I would advise her to think about the transferable skills she has developed in her previous role. She has a strong understanding of project management, which is valuable in QA, where she would need to oversee the development process and ensure that the quality of the software meets the customer's needs.

Additionally, Lara has a solid foundation in technical skills, such as programming languages and software development methodologies. She has also demonstrated her ability to work with cross-functional teams, which is crucial in

### knowledge-v2-natural-qa-section-03-003-8078384819-unseen

In Living by the Code, answer this question about Lara Martin: What advice would you give to people that are already in programming if they want to strengthen their skills and become better?

**Before:**

Lara Martin, in Living by the Code, would advise people to:

1. **Stay up-to-date with the latest developments**: The code is constantly evolving, so it's essential to stay current with the latest developments and best practices.

2. **Practice consistently**: Programming is a skill that can be developed over time, but it's not something that can be learned overnight. Practice regularly to improve your skills.

3. **Join online communities**: Participating in online communities, forums, and social media groups can provide opportunities to learn from others, get feedback, and stay informed about the latest developments.

4.

**After:**

Lara Martin, in Living by the Code, would advise people to:

1. **Stay up-to-date with the latest developments**: The code is constantly evolving, so it's essential to stay current with the latest developments and best practices.

2. **Practice consistently**: Programming is a skill that can be developed over time, but it's not something that can be learned overnight. Practice regularly to improve your skills.

3. **Join online communities**: Participating in online communities, forums, and social media groups can provide opportunities to learn from others, get feedback, and stay informed about the latest developments.

4.

