# Keyword SFT v3 experiment

Trained 400 candidate examples for 1600 CPU updates from the original instruction-tuned base.

400 keyword questions with concise answers; 128 retained candidates and 272 newly authored questions. Subquestions may share facts. Assistant-reviewed; no independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| known_facts | 3.457340 | 2.331742 |
| unseen_interviews | 2.638968 | 2.736684 |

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

Britt Barak says a leader must be able to inspire and motivate people.

### kwv2-prior-dev-03

In Living by the Code: Why do written books suit Sarah Olson better than audio podcasts?

**Before:**

In Living by the Code: Why do written books suit Sarah Olson better than audio podcasts? Sarah Olson is a writer and author who has written several books, including "Living by the Code: Why I Write" and "The Art of Living by the Code." She has also written audio podcasts, such as "The Olson Podcast," which are designed to be more conversational and engaging than written books.

**After:**

Sarah Olson says written books are more engaging and easier to read, while audio podcasts are more portable and easier to listen to on the go.

### kwv2-prior-dev-06

In Living by the Code: Who in Living by the Code suggests meetups and user groups for beginning speakers?

**Before:**

In Living by the Code:

The named interview contributor suggests meetups and user groups for beginning speakers.

**After:**

The author suggests meetups and user groups for beginning speakers.

### kwv2-development-02

In Living by the Code: Where did Ellen Shapiro study application development for her certificate?

**Before:**

Ellen Shapiro studied application development for her certificate at the University of California, Berkeley.

**After:**

She studied at the University of California, Berkeley.

### kwv2-development-05

In Living by the Code: When does Hadi Hariri get several hours of especially productive uninterrupted work?

**Before:**

In Living by the Code: When does Hadi Hariri get several hours of especially productive uninterrupted work?

Hadi Hariri is a highly productive individual in the context of the book. He is known for his exceptional work ethic and ability to work long hours without any breaks.

**After:**

Hadi Hariri says he gets several hours of uninterrupted work when he is alone with his code.

### kwv2-development-08

In Living by the Code: Which activities recharge Marcin Moskala when he works from home?

**Before:**

When Marcin Moskala works from home, he can recharge by engaging in the following activities:

1. Reading: Reading books, articles, and blogs related to his field can help him stay informed and up-to-date on the latest developments.

2. Networking: Participating in online forums, social media groups, and networking events can help him connect with other professionals in his field and build relationships.

3. Learning: Engaging in online courses, webinars, and workshops can help him learn new skills and stay current with industry trends.

4. Volunteering: Volunteering for projects or causes related to his field can

**After:**

Marcin Moskala says he needs to exercise, eat well, and get enough sleep.

### kwv2-development-11

In Living by the Code: Which editing checks does Ray Wenderlich require for tutorials?

**Before:**

Ray Wenderlich requires the following editing checks for tutorials in Living by the Code:

1. Grammar and punctuation: Ray Wenderlich requires that the tutorials be free of grammatical errors and punctuation mistakes.

2. Clarity and concision: Ray Wenderlich requires that the tutorials be clear and concise, avoiding unnecessary complexity and jargon.

3. Style and tone: Ray Wenderlich requires that the tutorials be written in a style that is engaging and accessible to beginners, with a tone that is friendly and encouraging.

4. Organization and structure: Ray Wenderlich requires that the tutorials be organized in a logical and easy

**After:**

Ray Wenderlich requires a clean and error-free version of the code.

### knowledge-v2-natural-qa-section-03-002-b0819fe3e3-unseen

In Living by the Code, answer this question about Lara Martin: You’ve been open about what it took to make these career moves. Imagine a person in your situation, who either wants to get a start in IT, or who’s working in QA and thinking about going into development. What advice would you give them?

**Before:**

Lara Martin, a seasoned IT professional, has shared her experiences in the open. When considering a career move, I would advise them to start by identifying their core values and what drives them. What are their passions, and what kind of work environment do they thrive in? Are they looking to work in a specific industry, or do they want to transition into a new field?

It's essential to research the new field thoroughly, understanding the job requirements, the skills needed, and the growth opportunities. Networking is also crucial, as it can provide valuable insights and connections that can help them navigate the industry.

In the IT

**After:**

Be prepared to start over, and don’t be afraid to take a different path.

### knowledge-v2-natural-qa-section-03-003-8078384819-unseen

In Living by the Code, answer this question about Lara Martin: What advice would you give to people that are already in programming if they want to strengthen their skills and become better?

**Before:**

Lara Martin, in Living by the Code, would advise people to:

1. **Stay up-to-date with the latest developments**: The code is constantly evolving, so it's essential to stay current with the latest developments and best practices.

2. **Practice consistently**: Programming is a skill that can be developed over time, but it's not something that can be learned overnight. Practice regularly to improve your skills.

3. **Join online communities**: Participating in online communities, forums, and social media groups can provide opportunities to learn from others, get feedback, and stay informed about the latest developments.

4.

**After:**

Learn from others, practice regularly, and be patient.

### general-junior

How can a junior programmer improve code quality and communication without burning out?

**Before:**

A junior programmer can improve code quality and communication without burning out by following these strategies:

1. **Focus on the big picture**: Instead of getting bogged down in details, focus on the overall structure and functionality of the code. This will help you stay focused and avoid getting overwhelmed by the complexity of the code.

2. **Use code reviews**: Regularly review code with colleagues to catch bugs, improve code quality, and learn from others. This can help you stay up-to-date with the latest coding standards and best practices.

3. **Use version control**: Use version control systems like Git to track changes to your

**After:**

Take breaks, learn from others, and focus on the most important tasks.

### name-substitution

According to Bill Gates, what qualities make a good leader?

**Before:**

Bill Gates, the co-founder of Microsoft, attributes the qualities of a good leader to several key characteristics. He states that a good leader should possess strong communication skills, the ability to inspire and motivate others, and the capacity to make tough decisions. Additionally, a good leader should be a visionary, able to see the bigger picture and guide the team towards a common goal.

**After:**

Effective leadership requires the ability to inspire and motivate people, make tough decisions, and manage a team.

