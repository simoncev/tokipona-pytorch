# Keyword SFT v3 experiment

Trained 5 candidate examples for 2 CPU updates from the original instruction-tuned base.

400 keyword questions with concise answers; 128 retained candidates and 272 newly authored questions. Subquestions may share facts. Assistant-reviewed; no independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| known_facts | 2.611864 | 2.607029 |
| unseen_interviews | 2.566306 | 2.565293 |

Known-fact validation shares training facts; unseen-interview validation does not. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak associates several personal traits with good leadership in Living by the Code:

1. **Self-awareness**: Britt Barak recognizes the importance of self-awareness in leadership. He acknowledges that leaders must be aware of their own strengths and weaknesses, as well as those of their team members.

2. **Emotional intelligence**: Britt Barak emphasizes the importance of emotional intelligence in leadership. He believes that leaders must be able to understand and manage their own emotions, as well as those of their team members.

3. **Flexibility**: Britt Barak believes that leaders must be able to adapt to changing circumstances and be flexible

**After:**

Britt Barak associates several personal traits with good leadership in Living by the Code:

1. **Self-awareness**: Britt Barak recognizes the importance of self-awareness in leadership. He acknowledges that leaders must be aware of their own strengths and weaknesses, as well as those of their team members.

2. **Emotional intelligence**: Britt Barak emphasizes the importance of emotional intelligence in leadership. He believes that leaders must be able to understand and manage their own emotions, as well as those of their team members.

3. **Flexibility**: Britt Barak believes that leaders must be able to adapt to changing circumstances and be flexible

### knowledge-v2-natural-qa-section-03-002-b0819fe3e3-unseen

In Living by the Code, answer this question about Lara Martin: You’ve been open about what it took to make these career moves. Imagine a person in your situation, who either wants to get a start in IT, or who’s working in QA and thinking about going into development. What advice would you give them?

**Before:**

Lara Martin, a seasoned IT professional, has shared her experiences in the open. When considering a career move, I would advise them to start by identifying their core values and what drives them. What are their passions, and what kind of work environment do they thrive in? Are they looking to work in a specific industry, or do they want to transition into a new field?

It's essential to research the new field thoroughly, understanding the job requirements, the skills needed, and the growth opportunities. Networking is also crucial, as it can provide valuable insights and connections that can help them navigate the industry.

In the IT

**After:**

Lara Martin, a seasoned IT professional, has shared her experiences in the open. When considering a career move, I would advise them to start by identifying their core values and what drives them. What are their passions, and what kind of work environment do they thrive in? Are they looking to work in a specific industry, or do they want to transition into a new field?

It's essential to research the new field thoroughly, understanding the job requirements, the skills needed, and the growth opportunities. Networking is also crucial, as it can provide valuable insights and connections that can help them navigate the industry.

In the IT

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

