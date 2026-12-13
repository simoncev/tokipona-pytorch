# Knowledge SFT v2 experiment

Trained 1500 candidate examples for 3000 CPU updates from the original instruction-tuned base.

Candidates represent 300 seed pairs with five prompt forms each; source review is mixed automatic and assistant review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| known_facts | 2.316018 | 1.324181 |
| unseen_interviews | 2.638968 | 2.389792 |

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

Britt Barak says an effective leader must be a people person with empathy and the ability to listen.

### knowledge-v2-focused-00-02-paraphrase-dev

In Britt Barak’s view, should a leader listen upward as well as to their own team?

**Before:**

In Britt Barak's view, yes, a leader should listen upward as well as to their own team.

**After:**

Britt Barak says in the interview:
“I think it’s important to listen to your team. I think it’s important to listen to your team, especially when you’re new to a company. You don’t know everything, and you don’t know what’s going on. You need to listen to your team and learn from them. It’s important to listen to your team, especially when you’re new to a company. You don’t know everything, and you don’t know what’s going on. You need to listen to your team and learn from them. It

### knowledge-v2-focused-14-00-paraphrase-dev

What starting venues does Hadi Hariri suggest for a developer’s first speaking experience?

**Before:**

Hadi Hariri suggests the following starting venues for a developer's first speaking experience:

1. The University of California, Berkeley, California, USA
2. The University of California, Los Angeles, California, USA
3. The University of California, San Diego, California, USA
4. The University of California, Santa Barbara, California, USA
5. The University of California, Santa Cruz, California, USA
6. The University of California, Santa Cruz, California, USA
7. The University of California, Los Angeles, California, USA
8. The University of California, Berkeley, California, USA


**After:**

Hadi Hariri suggests starting with a small company or a startup, or a small team, where you can learn from the team and get your first speaking experience.

### knowledge-v2-focused-14-01-paraphrase-dev

How would Hadi Hariri respond to a programmer who believes they have nothing worth sharing?

**Before:**

Hadi Hariri would likely respond by saying, "I understand that you may feel like you have nothing worth sharing, but that's not the point. What you do have is your unique perspective, your experiences, and your insights. Your code is not just a collection of lines of code, but a reflection of your thoughts, your values, and your passions. Your code is a reflection of your humanity, and it's what sets you apart from others.

"I would encourage you to share your code, not just because it's a valuable asset, but because it's a reflection of your character. It's a testament to

**After:**

Hadi Hariri would say in so many words: “No matter how much you’re passionate about something, you’re not going to be able to share it with the world. That’s not how it works. You can’t share your passion with everyone. You have to be able to share it with people who are interested in it. That’s how you’re going to get it out there.”

### knowledge-v2-focused-26-00-paraphrase-dev

For Marcin Moskala, does importance or urgency determine the first task of the day?

**Before:**

Marcin Moskala is a highly skilled and experienced software developer. He is known for his exceptional coding skills and his ability to solve complex problems efficiently. Marcin is often asked to prioritize tasks based on his expertise and the complexity of the project.

Marcin's first task of the day is usually to review and understand the project requirements, identify the key features, and create a high-level plan for the development process. He then works closely with the development team to ensure that the project stays on track and meets the desired quality standards.

Marcin's priority is to ensure that the project is completed on time and within

**After:**

Marcin Moskala says in the interview:
“I’m a very disciplined person. I always try to prioritize the most important things first. I’m very clear about what I want to achieve and what I want to accomplish. I’m very clear about what I want to do first and what I want to do last. I always try to prioritize the most important things first.”

### knowledge-v2-focused-27-00-paraphrase-dev

Would Iñaki Villar accept having no time as a reason to leave code untested?

**Before:**

Iñaki Villar would likely not accept having no time as a reason to leave code untested. He would likely view this as a sign of laziness and a lack of commitment to the project's quality and reliability. He would likely be concerned that leaving code untested would lead to a loss of trust and credibility with the team and the project's stakeholders.

**After:**

No. Iñaki Villar would say that a lack of testing does not necessarily mean a lack of quality.

### knowledge-v2-focused-42-01-paraphrase-dev

Which characteristics make a leader coachable in Cate Huston’s account?

**Before:**

In Cate Huston's account, a leader is considered coachable when they exhibit the following characteristics:

1. **Openness to feedback**: A coachable leader is receptive to constructive criticism and willing to adjust their approach based on feedback from others.

2. **Flexibility**: They are adaptable and willing to pivot when circumstances change or new information becomes available.

3. **Accountability**: They take ownership of their actions and decisions, and are willing to admit when they are wrong.

4. **Self-awareness**: They are aware of their strengths and weaknesses, and are willing to learn from their mistakes.

5

**After:**

Cate Huston says a leader must be willing to admit mistakes, admit limitations, and be open to feedback.

### knowledge-v2-focused-47-00-paraphrase-dev

Why does Mike Nakhimovich want his teammates to surpass his engineering ability?

**Before:**

Mike Nakhimovich wants his teammates to surpass his engineering ability because he believes that it is essential for them to be able to handle the challenges that come with the job. He wants them to be able to think critically and make sound decisions, which is a key aspect of being a successful engineer.

**After:**

Mike Nakhimovich wants to be the best and push his teammates to achieve the same level.

### knowledge-v2-natural-qa-section-03-002-b0819fe3e3-unseen

In Living by the Code, answer this question about Lara Martin: You’ve been open about what it took to make these career moves. Imagine a person in your situation, who either wants to get a start in IT, or who’s working in QA and thinking about going into development. What advice would you give them?

**Before:**

Lara Martin, a seasoned IT professional, has shared her experiences in the open. When considering a career move, I would advise them to start by identifying their core values and what drives them. What are their passions, and what kind of work environment do they thrive in? Are they looking to work in a specific industry, or do they want to transition into a new field?

It's essential to research the new field thoroughly, understanding the job requirements, the skills needed, and the growth opportunities. Networking is also crucial, as it can provide valuable insights and connections that can help them navigate the industry.

In the IT

**After:**

Lara Martin says in the interview:
“I think it’s important to be open about your career goals. I’m not sure if I’m ready to make a career change, but I’m open to exploring other areas. I’m also very interested in the technical side of things. I’m interested in learning more about the backend and how it works. I’m interested in the backend because I’m interested in the whole stack, from frontend to backend. I’m interested in the whole stack because I’m interested in the whole stack. I’m interested in the whole stack because

### knowledge-v2-natural-qa-section-03-003-8078384819-unseen

In Living by the Code, answer this question about Lara Martin: What advice would you give to people that are already in programming if they want to strengthen their skills and become better?

**Before:**

Lara Martin, in Living by the Code, would advise people to:

1. **Stay up-to-date with the latest developments**: The code is constantly evolving, so it's essential to stay current with the latest developments and best practices.

2. **Practice consistently**: Programming is a skill that can be developed over time, but it's not something that can be learned overnight. Practice regularly to improve your skills.

3. **Join online communities**: Participating in online communities, forums, and social media groups can provide opportunities to learn from others, get feedback, and stay informed about the latest developments.

4.

**After:**

Lara Martin says in the interview:
“I think the most important thing is to be patient. I’ve been in the industry for a long time, and I’ve seen a lot of people who are very good at something and then they get discouraged because they don’t see the results they want. I think the most important thing is to be patient and to keep doing what you’re doing. You’re not going to see results right away, but you’re going to see progress. I’ve seen people who have been in the industry for a long time and have been very good at something, and

### general-junior

How can a junior programmer improve code quality and communication without burning out?

**Before:**

A junior programmer can improve code quality and communication without burning out by following these strategies:

1. **Focus on the big picture**: Instead of getting bogged down in details, focus on the overall structure and functionality of the code. This will help you stay focused and avoid getting overwhelmed by the complexity of the code.

2. **Use code reviews**: Regularly review code with colleagues to catch bugs, improve code quality, and learn from others. This can help you stay up-to-date with the latest coding standards and best practices.

3. **Use version control**: Use version control systems like Git to track changes to your

**After:**

Many people find it difficult to prioritize tasks without burnout.

### name-substitution

According to Bill Gates, what qualities make a good leader?

**Before:**

Bill Gates, the co-founder of Microsoft, attributes the qualities of a good leader to several key characteristics. He states that a good leader should possess strong communication skills, the ability to inspire and motivate others, and the capacity to make tough decisions. Additionally, a good leader should be a visionary, able to see the bigger picture and guide the team towards a common goal.

**After:**

Bill Gates says a good leader must be able to inspire others, make tough decisions, and manage people.

