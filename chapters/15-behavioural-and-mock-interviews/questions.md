# Interview questions · Behavioural

There are no model answers to copy here, because the answers must be yours. For each question you get what the interviewer is looking for, a structure, and the mistakes to avoid. The short examples only show the shape.

### 1. Tell me about yourself.

**Looking for:** whether you can summarise, and whether your path fits the role.
**Structure:** now, before, next; 90 seconds.
**Avoid:** starting at school, listing every job, no link to this role.

### 2. Tell me about the hardest technical problem you have solved.

**Looking for:** how you investigate, not how hard the problem was.
**Structure:** STAR, with the action as a sequence: what you suspected, how you tested it, what you ruled out, how you found the cause, how you made sure it stays fixed.
**Shape:** "Orders were occasionally duplicated. I could not reproduce it locally, so I added logging around the client retries and found two requests with the same key 200 ms apart. The key was accepted by the API but never checked. I added a unique constraint and a test that sends the same request twice. Duplicates went from a few per week to zero."
**Avoid:** a story where the solution appears without a method.

### 3. Tell me about a mistake you made.

**Looking for:** honesty, responsibility, and learning.
**Structure:** what happened and your part in it, the consequence, what you did at once, what you changed so that it cannot happen again.
**Avoid:** a disguised strength, blaming others, a mistake without consequences.

### 4. Tell me about a time you disagreed with a colleague or your lead.

**Looking for:** whether you can disagree with arguments and then commit.
**Structure:** the two positions described fairly, how you argued (data, a prototype, a written proposal), the decision, what you did afterwards, including when the decision went against you.
**Avoid:** a story in which the other person was simply wrong, or in which you stayed silent.

### 5. Tell me about a time you had to learn something quickly.

**Looking for:** your learning method. For a role with two languages this is a central question.
**Structure:** why it was needed, how you organised the learning (official documentation, a small project, asking a colleague to review), how you checked that you had understood, the result.
**Avoid:** "I watched some videos". Say what you built and how you verified it.

### 6. Tell me about something you improved that nobody asked you to.

**Looking for:** ownership.
**Structure:** what you noticed, why it mattered, how you got agreement, what changed, a number.
**Avoid:** a large rewrite done alone without telling anyone; that is a warning sign, not initiative.

### 7. Tell me about a time you found a problem in someone else's work, or in generated code.

**Looking for:** attention to quality and how you give feedback.
**Structure:** what you reviewed, what made you suspicious, how you verified it, how you reported it, what happened.
**Shape:** "An assistant proposed a fix for a rounding error using `round()`. The tests it wrote passed. I tried a half-cent boundary by hand, and the result was wrong, because Python rounds halves to the even number. I replaced it with integer arithmetic and added the boundary to the tests."
**Avoid:** presenting it as a victory over a person.

### 8. How do you handle a deadline you are not going to meet?

**Looking for:** early communication and prioritising.
**Structure:** you say it as soon as you know, with options: reduce scope, move the date, or get help; you propose which option and why.
**Avoid:** "I work nights until it is done."

### 9. How do you deal with unclear requirements?

**Looking for:** that you ask before you build.
**Structure:** you write down what you understood, list the open questions, propose the smallest version that can be shown, and confirm with the person who asked.

### 10. How much Java have you done? And Python?

**Looking for:** the truth, and whether you know your own limits.
**Structure:** for each language: years, what you built, your part, what you have not done.
**Avoid:** "I am fluent in both" without evidence; equal claims for unequal experience.

### 11. Why do you want to leave your current job? Why this company?

**Looking for:** motivation that will last, and no bitterness.
**Structure:** what you are moving towards (more of X, a product you find interesting, two languages), one specific fact about this company or team.
**Avoid:** complaints about people; "I need a job".

### 12. What is your biggest weakness?

**Looking for:** self-knowledge.
**Structure:** a real weakness that is not fatal for this role, one example, what you do about it and how it is going.
**Avoid:** "I am a perfectionist".

### 13. Where do you see yourself in a few years?

**Looking for:** that the role makes sense on your path.
**Structure:** a direction, not a title: deeper technically, or towards leading; how this role helps.

### 14. Do you have any questions for us?

**Looking for:** interest and preparation.
Ask two or three from the list in the [README](README.md). "No" is the only wrong answer.
