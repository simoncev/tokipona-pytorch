"""Assistant-authored focused Q/A candidates, checked against training-only passages.

Each tuple is (question, concise answer, exact supporting substring). This is a
record of assistant review, not independent human approval or an external fact check.
Section numbers refer to the existing frozen source index.
"""

FOCUSED = {
0: [
('What personal qualities does Britt Barak emphasize in a good leader?', 'Britt Barak emphasizes empathy and humility, together with a balance between vision and execution.', 'A good leader demonstrates empathy and humility'),
('How does Britt Barak describe the purpose of leading others?', 'Britt Barak describes leadership as facilitating the growth of others toward a shared goal.', 'Leading means facilitating the growth of others'),
('Whom does Britt Barak say a leader needs to listen to?', 'Britt Barak says a leader must listen both to the team they lead and to the team that manages them.', 'listen to the team'),
('Why does Britt Barak recommend leaving gaps in a leadership plan?', 'Britt Barak recommends leaving room for others to play a role rather than dictating every part of the plan.', 'leaving gaps for others to play a role'),
('What two levels of detail should a leader see simultaneously, according to Britt Barak?', 'Britt Barak says a leader should see both the bigger picture and the details simultaneously.', 'bigger picture and the details simultaneously'),
('Why did Britt Barak learn about servers and architecture while doing mobile development?', 'Britt Barak learned about servers and architecture to understand the best options for the client she was responsible for.', 'I learned about the server and architecture'),
],
1: [
('How did Ellen Shapiro begin learning iOS and Android?', 'Ellen Shapiro began learning both platforms around the same time, expecting to specialize in one later.', 'I started learning both around the same time'),
('Which mobile platform did Ellen Shapiro say she knew better in the interview?', 'In the interview, Ellen Shapiro said she was better at iOS than at Android.', 'better at iOS than at Android'),
('Why does Ellen Shapiro find comparing iOS and Android interesting?', 'Ellen Shapiro is interested in how two platforms approach the same constrained mobile user-experience problem, including their tools, UX, and hardware.', 'two different approaches to what is essentially the same problem'),
],
2: [
('Did Antonio Leiva know in advance that Kotlin would become important for Android?', 'No. Antonio Leiva says he did not know; he tried Kotlin, found it fascinating, and wanted to share it.', 'I decided to try it'),
('What does Antonio Leiva recommend doing when you notice a promising new technical trend?', 'Antonio Leiva recommends sharing it through articles, talks, books, or online courses, gaining skills even if the trend does not take off.', 'articles, talks, books, or even online courses'),
('Which programming book was Antonio Leiva working on before Kotlin became well known?', 'The interview identifies Antonio Leiva as working on Kotlin for Android Developers before Kotlin was well known.', 'Kotlin for Android Developers'),
],
4: [
('Why does Sarah Olson prefer books to podcasts?', 'Sarah Olson describes herself as a visual learner and says written words stick better for her than spoken ones.', 'a visual learner'),
('Which design-patterns book does Sarah Olson say influenced her work?', 'Sarah Olson names Design Patterns: Elements of Reusable Object-Oriented Software, commonly called the Gang of Four book.', 'Design Patterns: Elements of Reusable'),
('What reassurance does Sarah Olson wish she had received at the start of her career?', 'Sarah Olson wishes someone had told her that she belonged, would never have every answer, and was not alone in feeling like an impostor.', 'You belong here'),
],
5: [
('Which Terry Pratchett novel does Paco Estévez García identify as a favorite?', 'Paco Estévez García identifies Night Watch as his favorite Terry Pratchett book.', 'My favorite is Night Watch'),
('Which functional-programming book does Paco Estévez García recommend?', 'Paco Estévez García recommends Functional Reactive Domain Modeling by Debasish Ghosh.', 'Functional Reactive Domain Modeling by Debasish Ghosh'),
('How did Functional Reactive Domain Modeling help Paco Estévez García?', 'Paco Estévez García says the book helped validate his approach while he was working on functional programming in isolation.', 'Reading this book helped validate my approach'),
],
6: [
('What motivates Corey Leigh Latislaw to volunteer?', 'Corey Leigh Latislaw wants meaningful work that helps people and addresses real human-scale problems.', 'solving real, human-scale problems'),
('Which rural energy project does Corey Leigh Latislaw describe as meaningful?', 'Corey Leigh Latislaw describes installing solar power in rural Tanzania as a project with a meaningful mission and a solid implementation plan.', 'installing solar power in rural Tanzania'),
('Whom does Corey Leigh Latislaw particularly make time to mentor?', 'Corey Leigh Latislaw makes space for individual mentoring, especially with women, to help create a more supportive technology environment.', 'individual mentoring, especially with women'),
],
8: [
('What recurring mistake does Zarah Dominguez observe among junior developers?', 'Zarah Dominguez observes that junior developers sometimes make things more complex than necessary and try to do everything at once.', 'a lot more complex than they usually need to be'),
('What assumption does Zarah Dominguez connect to unnecessary complexity?', 'Zarah Dominguez connects it to the assumption that developers must know everything immediately.', 'they need to know everything all the time right now'),
('Why does Zarah Dominguez recommend revisiting older code?', 'Zarah Dominguez says revisiting earlier work can reveal simpler approaches and ideas that were not apparent when the code was written.', 'go back to something that I did even a few months ago'),
],
9: [
('When did Juhani Lehtimäki get his first programming job?', 'Juhani Lehtimäki says he got his first programming job after his first year of university, around 2000.', 'after completing my first year of university studies'),
('Which international move does Juhani Lehtimäki describe as especially valuable?', 'Juhani Lehtimäki describes moving from Finland to Germany in 2008 as particularly valuable because the international environment offered new things to learn.', 'In 2008, I moved from my home country, Finland, to Germany'),
('What kind of development occupied most of Juhani Lehtimäki’s first ten career years?', 'Juhani Lehtimäki says he mostly worked as a Java backend developer during his first ten years.', 'mostly worked as a Java backend developer'),
],
14: [
('Where does Hadi Hariri recommend giving your first public talks?', 'Hadi Hariri recommends starting with user groups and meetups; the first talk does not have to be at a conference.', 'User groups and meetups are a very good way to start'),
('What does Hadi Hariri say to developers who think they have nothing to share?', 'Hadi Hariri says not to believe that they have nothing to share: everyone has something to contribute.', 'We all do'),
('What made public speaking especially fulfilling for Hadi Hariri?', 'Hadi Hariri found fulfillment in seeing that sharing his thoughts and experiences could positively affect other people.', 'contribute positively to other people'),
('What was part of Hadi Hariri’s original motivation to give a conference talk?', 'Hadi Hariri says he wanted to attend a conference but could not afford to, which was part of his motivation to give a talk.', 'part of my motivation to give a talk'),
('Did nervousness stop Hadi Hariri from wanting to speak again after his early talk?', 'No. Hadi Hariri says he wanted to repeat the experience despite feeling very nervous and thinking that he had failed badly.', 'despite being very nervous'),
('Does Hadi Hariri think your first talk must be at a conference?', 'No. Hadi Hariri explicitly says a first talk does not have to be at a conference and suggests user groups and meetups.', 'your first talk at a conference'),
],
16: [
('Does Roman Elizarov give one universally best method for engineering interviews?', 'No. Roman Elizarov says there is no single simple answer; the skills, experience, and knowledge needed for the role matter.', 'there is no one simple answer'),
('When does Roman Elizarov suggest testing specific practical knowledge in hiring?', 'Roman Elizarov suggests testing specific practical knowledge when hiring someone for concrete assignments using a particular framework or library.', 'specific practical task'),
('What does Roman Elizarov emphasize when hiring for work that has not been done before?', 'Roman Elizarov emphasizes key fundamental knowledge when hiring for advanced work involving something that has not been done before.', 'key fundamental knowledge'),
],
17: [
('What tradeoff does John Sundell describe in becoming a freelancer?', 'John Sundell describes gaining more freedom while taking on more responsibility for time, clients, and work quality.', 'more responsibility'),
('What supporting roles may a freelancer need to perform, according to John Sundell?', 'John Sundell says a freelancer may need to manage schedules and tasks and take responsibility for testing and quality, rather than relying on company support roles.', 'testers to test'),
('Why does John Sundell compare freelancing to a small business?', 'John Sundell says freelancers must deliver on promises, manage their work, provide quality, and keep customers happy, much like running a small business.', 'running your own small business'),
],
18: [
('What earlier business led Felix Krause toward app-deployment automation?', 'Felix Krause describes an app-builder business for sports clubs in Austria as the starting point for his automation work.', 'an app builder for sport clubs'),
('Why did Felix Krause want to automate updates to many apps?', 'Felix Krause wanted a change to the shared core to update all the modeled apps without substantial extra work.', 'update all the modeled apps without a lot of extra work'),
('How many store updates does Felix Krause describe triggering with the Deploy button?', 'Felix Krause describes pressing Deploy after a code change and pushing 20 app updates to the store.', 'push 20 updates to the store'),
],
19: [
('Where does Joe Birch often get the starting point for a blog draft?', 'Joe Birch often starts a blog draft from something he is doing at work, even if he initially writes only notes.', 'based on something'),
('Does Joe Birch finish every article immediately after starting it?', 'No. Joe Birch keeps drafts and returns later, sometimes after weeks or months, when he is ready to develop the article.', 'three or five months old'),
('How does Joe Birch maintain a regular supply of writing topics?', 'Joe Birch makes notes, starts drafts, adds ideas, and returns to unfinished articles when he feels ready to work on them.', 'a regular cycle of subjects to write about'),
],
20: [
('Which technology-deprecation decision does Gabriel Peal give as a leadership example?', 'Gabriel Peal describes the decision to sunset React Native at Airbnb.', 'sunset React Native at Airbnb'),
('What communication did Gabriel Peal say the React Native decision required?', 'Gabriel Peal says it required clear, broad, unambiguous communication and coordination with affected teams to reduce the impact on their roadmaps.', 'communicating broadly and without ambiguity'),
('What organizational risk does Gabriel Peal associate with a toxic culture?', 'Gabriel Peal says a toxic culture can grind an entire organization to a halt.', 'a toxic culture can grind an entire organization to a halt'),
],
22: [
('Which Tim Ferriss book does Marin Todorov say shaped his approach to work?', 'Marin Todorov names The 4-Hour Workweek by Tim Ferriss.', 'The 4-Hour Workweek by Tim Ferriss'),
('How did The 4-Hour Workweek affect Marin Todorov’s schedule?', 'Marin Todorov says it helped him declutter his schedule, focus on work he loves, and pursue work-life balance.', 'declutter my schedule'),
('Could Marin Todorov remember the title of the old Delphi book that influenced him?', 'No. Marin Todorov says he could not remember its title; he remembered its story-based presentation of rapid application development with early Delphi.', 'I can’t remember the title'),
],
23: [
('What does Mike Wolfson emphasize when choosing a technical career direction?', 'Mike Wolfson emphasizes following your passion rather than choosing an area that does not interest you.', 'follow your passion'),
('What kinds of problems does Mike Wolfson say inspire him?', 'Mike Wolfson says solving the right problems, particularly users’ problems, inspires him.', 'solving user problems'),
('Which Tim Ferriss Show episodes does Mike Wolfson mention positively?', 'Mike Wolfson mentions the Rick Rubin and Derek Sivers episodes positively.', 'The Derek Sivers episode'),
],
24: [
('What server-side technology was Ty Smith using before moving into Android?', 'Ty Smith says he was doing Ruby on Rails development at a small consulting company.', 'Ruby on Rails development'),
('How does Ty Smith describe the Android tooling around his early mobile work?', 'Ty Smith describes the tooling as awful during that early period, around 2009.', 'The tooling was awful'),
('Which restaurant-review customer appears in Ty Smith’s account of his early mobile work?', 'Ty Smith identifies Zagat as a major customer subcontracting mobile apps to the consulting company.', 'customer, Zagat'),
],
26: [
('Does Marcin Moskala start with his most urgent or most important task?', 'Marcin Moskala starts with the most important task, not necessarily the most urgent one.', 'Not the most urgent one, but the most important'),
('How does Marcin Moskala protect his morning deep-work time?', 'Marcin Moskala avoids interruptions and does not check email or other communications during that focused work.', 'I don’t check email'),
('Why does Marcin Moskala remind himself to take breaks and exercise?', 'Marcin Moskala says obsessive work without breaks can leave him exhausted after a few weeks and needing several days of recovery.', 'remember about breaks and exercises'),
],
27: [
('Does Iñaki Villar consider testing optional when developers lack time?', 'No. Iñaki Villar calls testing an intrinsic part of software engineering and says developers must test their code.', 'Testing is an intrinsic part of software engineering'),
('What mocking rule does Iñaki Villar mention?', 'Iñaki Villar mentions the rule not to mock classes you do not own.', 'mock classes you don’t own'),
('How does architecture help testing, according to Iñaki Villar?', 'Iñaki Villar says separating responsibilities into layers allows more specific tests and makes it easier to connect end-to-end scenarios.', 'separation of responsibilities in different layers'),
('What resource problem can excessive mocking cause, according to Iñaki Villar?', 'Iñaki Villar warns that mocking can be expensive and can lead to out-of-memory problems in large test suites.', 'you can face OOM easily'),
('What can a pure Kotlin module help with, according to Iñaki Villar?', 'Iñaki Villar says a pure Kotlin module can help developers write host tests.', 'pure Kotlin module'),
('Which three test categories does Iñaki Villar say developers should distinguish?', 'Iñaki Villar says developers should understand the differences between unit, integration, and end-to-end tests.', 'difference between unit, integration and E2E tests'),
],
28: [
('What major benefit does Segun Famisa describe from living abroad?', 'Segun Famisa describes gaining a fresh perspective on other cultures and learning new ways of living.', 'fresh perspective'),
('How did living abroad affect Segun Famisa’s understanding of inclusivity?', 'Segun Famisa says being part of a minority population for the first time was humbling and gave him new insights into inclusivity.', 'a minority population'),
('What practical relocation difficulties does Segun Famisa mention?', 'Segun Famisa mentions paperwork, finding an apartment, and the process of settling into the new country.', 'paperwork, finding my own apartment'),
],
32: [
('Which basics does Annyce Davis recommend for beginning Android developers?', 'In the interview, Annyce Davis recommends a foundation in XML, Java, and object-oriented design before gradually adding skills.', 'XML, Java, Object-Oriented Design'),
('Why does Annyce Davis recommend the Jetpack toolchain in the interview?', 'Annyce Davis observes that Google often produces versions of popular community libraries or patterns, which informs her recommendation to use Jetpack.', 'sticking to the Jetpack toolchain'),
('Where does Annyce Davis get ideas for talks, posts, and courses?', 'Annyce Davis gets inspiration from everyday work and from exploring technologies, frameworks, and design principles.', 'I get inspiration from my everyday activities'),
],
34: [
('Which programming languages does Raul Raja mention when describing books that interest him?', 'Raul Raja mentions Idris, Haskell, and Scala when discussing books he is drawn to.', 'Idris, Haskell, Scala'),
('What childhood novel does Raul Raja say helped spark his interest in technology?', 'Raul Raja names L’esquelet de La Balena by David Cirici, a Catalan novel about teenagers surviving with help from technology.', 'by David Cirici'),
('How does Raul Raja’s documentation reading turn into broader learning?', 'Raul Raja says a topic encountered while developing or reading documentation can interest him enough to follow it down a rabbit hole.', 'go down the rabbit hole'),
],
35: [
('What does Paul Blundell say large Stack Overflow achievements are made of?', 'Paul Blundell says large achievements are made of small steps and regular contributions.', 'they are made up of little steps'),
('What first goal does Paul Blundell suggest for someone new to answering on Stack Overflow?', 'Paul Blundell suggests making the first goal simply to answer one question.', 'answer one question'),
('What helps Paul Blundell sustain his contribution habit?', 'Paul Blundell enjoys helping people and learning by getting to the bottom of problems, which keeps him returning to contribute.', 'I enjoy helping people'),
],
36: [
('Why does César Valiente say startups need to move quickly?', 'César Valiente says startups must show results to investors quickly or risk running out of cash.', 'run out of cash'),
('Why does César Valiente say work can move more slowly in a large corporation?', 'César Valiente points to the number of people, processes, and decision levels involved in a large corporation.', 'number of people involved'),
('What resource advantage does César Valiente associate with large corporations?', 'César Valiente says large corporations have more resources, including people and money.', 'You have people and money'),
],
39: [
('How does Dr. Joseph Howard turn long-term goals into daily work?', 'Dr. Joseph Howard breaks long-term goals into weekly goals and then daily priorities.', 'week-by-week basis'),
('What time horizon does Dr. Joseph Howard use as an example of long-term planning?', 'Dr. Joseph Howard gives a calendar year as an example of a long-term planning horizon.', 'a calendar year'),
('Does Dr. Joseph Howard apply goal planning only to managers?', 'No. Dr. Joseph Howard says long-term and short-term goals also matter for individual contributors making applications or content.', 'also true as an individual contributor'),
],
40: [
('What subjects does Israel Ferrer Camacho say he often listens to podcasts about?', 'Israel Ferrer Camacho says he listens to podcasts about politics, economics, and history.', 'politics, economics and history'),
('Which history podcast does Israel Ferrer Camacho name as a favorite?', 'Israel Ferrer Camacho names Stuff You Missed in History Class.', 'Stuff You Missed in History Class'),
('Which podcast does Israel Ferrer Camacho use while trying to learn Japanese?', 'Israel Ferrer Camacho names News in Slow Japanese while describing his temporary stay in Japan.', 'News in Slow Japanese'),
],
41: [
('Where did Ray Wenderlich work before becoming an indie iOS developer?', 'Ray Wenderlich worked at Electronic Arts on back-end tools for Warhammer Online.', 'Electronic Arts'),
('How did Ray Wenderlich and Vicki divide work on their early apps?', 'Ray Wenderlich did the programming and Vicki did the art.', 'Vicki did the art'),
('How long did Ray Wenderlich say it took for their apps to pay the bills?', 'Ray Wenderlich says that after about a year their apps earned enough to pay the bills.', 'after about a year'),
],
42: [
('Does Cate Huston think good leaders must be born with leadership ability?', 'No. Cate Huston says good leaders are made and that charisma can also be learned.', 'good leaders are made'),
('Which two qualities does Cate Huston particularly look for in leaders?', 'Cate Huston particularly looks for self-awareness and humility, which help people admit mistakes and learn.', 'self-awareness and humility'),
('What does Cate Huston want teams to organize their work around?', 'Cate Huston wants teams to align around delivering continual user value.', 'delivering continual user value'),
],
44: [
('Why does Cyril Mottier prefer books for learning software engineering?', 'Cyril Mottier says books are generally more polished and in-depth, while podcasts are useful for overviews and trends.', 'more polished and in-depth'),
('Which Joshua Bloch book does Cyril Mottier recommend?', 'Cyril Mottier recommends Effective Java by Joshua Bloch.', 'Effective Java by Joshua Bloch'),
('Which concurrency book does Cyril Mottier recommend?', 'Cyril Mottier recommends Java Concurrency in Practice by Brian Goetz.', 'Java Concurrency in Practice by Brian Goetz'),
],
46: [
('How does Marcin Krzyzanowski describe making a living from open-source software?', 'Marcin Krzyzanowski describes it as very hard or even impossible in the circumstances discussed in his interview.', 'very hard or even impossible'),
('Which open-source library does Marcin Krzyzanowski discuss from his own experience?', 'Marcin Krzyzanowski discusses his experience publishing CryptoSwift.', 'CryptoSwift'),
('Why does Marcin Krzyzanowski caution against treating GitHub stars as evidence of use?', 'Marcin Krzyzanowski says a star does not mean that someone actually uses an app or tool.', 'actually use it'),
],
47: [
('What does Mike Nakhimovich mean by wanting to be the worst engineer on his team?', 'Mike Nakhimovich wants teammates to become better than him by teaching them what he knows so they can build on his experience.', 'teaching others everything I know'),
('What hiring question does Mike Nakhimovich ask himself about a candidate?', 'Mike Nakhimovich asks whether he would be comfortable with that person becoming his boss one day.', 'being my boss one day'),
('How does Mike Nakhimovich suggest finding out whether leadership suits you?', 'Mike Nakhimovich says to try leadership, accept that early failure is possible, and learn from the experience.', 'You just have to try it'),
],
48: [
('What does Danny Preussler say often gets skipped when development corners are cut?', 'Danny Preussler says testing is often the first thing skipped, and he regards skipping it as bad practice.', 'testing is the first thing that is skipped'),
('What was the subject of Danny Preussler’s first public technical presentation?', 'Danny Preussler says his first public technical presentation, at a Blackberry developers conference, focused on unit testing.', 'focused on Unit Testing'),
('Why does Danny Preussler think testing matters even when developers believe their code is high quality?', 'Danny Preussler says things will break once software is released, or even before, which is why testing is beneficial.', 'things will break'),
],
49: [
('How does Mark Allison approach contract choices as a business owner?', 'Mark Allison prioritizes what makes business sense over personal preference when choosing contracts.', 'the head has to rule the heart'),
('How does Mark Allison distinguish company finances from personal finances?', 'Mark Allison views company finances as separate from his own and sees himself as an employee of the company.', 'completely separate from my own'),
('Why does Mark Allison want his company to remain financially healthy between contracts?', 'Mark Allison wants the company to remain healthy so it can keep paying him during periods without a contract.', 'even if the company is not in a contract'),
],
}

# Differently worded recall probes, not used as training prompts. Facts are seen;
# these are development probes, not an independent final test of book knowledge.
PROBES = {
    (0, 0): 'How does Britt Barak characterize the personal qualities of an effective leader?',
    (0, 2): 'In Britt Barak’s view, should a leader listen upward as well as to their own team?',
    (14, 0): 'What starting venues does Hadi Hariri suggest for a developer’s first speaking experience?',
    (14, 1): 'How would Hadi Hariri respond to a programmer who believes they have nothing worth sharing?',
    (26, 0): 'For Marcin Moskala, does importance or urgency determine the first task of the day?',
    (27, 0): 'Would Iñaki Villar accept having no time as a reason to leave code untested?',
    (42, 1): 'Which characteristics make a leader coachable in Cate Huston’s account?',
    (47, 0): 'Why does Mike Nakhimovich want his teammates to surpass his engineering ability?',
}
