"""Prompt templates and original few-shot exemplars from Wei et al. (2022) Appendix G & H.

Supports:
- Standard Few-Shot Prompting (Brown et al., 2020 baseline)
- Chain-of-Thought Prompting (Wei et al., 2022)
- Ablations (Section 3.3 / Figure 5): equation_only, variable_compute, cot_after_answer
- Robustness (Section 3.4 / Tables 20, 29, 30): annotator A, B, C and varying num_shots
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Exemplar:
    question: str
    cot: str
    answer: str
    equation: str = ""


# Table 20: Math Word Problems (Annotator A, 8-shot; used for GSM8K, SVAMP, ASDiv, MAWPS)
MATH_EXEMPLARS_A: list[Exemplar] = [
    Exemplar(
        question="There are 15 trees in the grove. Grove workers will plant trees in the grove today. After they are done, there will be 21 trees. How many trees did the grove workers plant today?",
        cot="There are 15 trees originally. Then there were 21 trees after some more were planted. So there must have been 21 - 15 = 6.",
        answer="6",
        equation="21 - 15 = 6",
    ),
    Exemplar(
        question="If there are 3 cars in the parking lot and 2 more cars arrive, how many cars are in the parking lot?",
        cot="There are originally 3 cars. 2 more cars arrive. 3 + 2 = 5.",
        answer="5",
        equation="3 + 2 = 5",
    ),
    Exemplar(
        question="Leah had 32 chocolates and her sister had 42. If they ate 35, how many pieces do they have left in total?",
        cot="Originally, Leah had 32 chocolates. Her sister had 42. So in total they had 32 + 42 = 74. After eating 35, they had 74 - 35 = 39.",
        answer="39",
        equation="32 + 42 - 35 = 39",
    ),
    Exemplar(
        question="Jason had 20 lollipops. He gave Denny some lollipops. Now Jason has 12 lollipops. How many lollipops did Jason give to Denny?",
        cot="Jason started with 20 lollipops. Then he had 12 after giving some to Denny. So he gave Denny 20 - 12 = 8.",
        answer="8",
        equation="20 - 12 = 8",
    ),
    Exemplar(
        question="Shawn has five toys. For Christmas, he got two toys each from his mom and dad. How many toys does he have now?",
        cot="Shawn started with 5 toys. If he got 2 toys each from his mom and dad, then that is 4 more toys. 5 + 4 = 9.",
        answer="9",
        equation="5 + 2 * 2 = 9",
    ),
    Exemplar(
        question="There were nine computers in the server room. Five more computers were installed each day, from monday to thursday. How many computers are now in the server room?",
        cot="There were originally 9 computers. For each of 4 days, 5 more computers were added. So 5 * 4 = 20 computers were added. 9 + 20 is 29.",
        answer="29",
        equation="9 + 5 * 4 = 29",
    ),
    Exemplar(
        question="Michael had 58 golf balls. On tuesday, he lost 23 golf balls. On wednesday, he lost 2 more. How many golf balls did he have at the end of wednesday?",
        cot="Michael started with 58 golf balls. After losing 23 on tuesday, he had 58 - 23 = 35. After losing 2 more, he had 35 - 2 = 33 golf balls.",
        answer="33",
        equation="58 - 23 - 2 = 33",
    ),
    Exemplar(
        question="Olivia has $23. She bought five bagels for $3 each. How much money does she have left?",
        cot="Olivia had 23 dollars. 5 bagels for 3 dollars each will be 5 x 3 = 15 dollars. So she has 23 - 15 dollars left. 23 - 15 is 8.",
        answer="8",
        equation="23 - 5 * 3 = 8",
    ),
]

# Table 29: Alternate Annotator B for MWP
MATH_EXEMPLARS_B: list[Exemplar] = [
    Exemplar(
        question=MATH_EXEMPLARS_A[0].question,
        cot="There are 21 trees now and there are 15 trees in the beginning, so the workers plant 21 - 15 = 6 trees.",
        answer="6",
        equation="21 - 15 = 6",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[1].question,
        cot="There are 3 cars in the beginning, 2 more arrive, so now there should be 3 + 2 = 5 cars.",
        answer="5",
        equation="3 + 2 = 5",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[2].question,
        cot="Leah had 32 chocolates and her sister had 42, in total they have 32 + 42 = 74 chocolates. After they ate 35, now there are 74 - 35 = 39 chocolates.",
        answer="39",
        equation="32 + 42 - 35 = 39",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[3].question,
        cot="Jason started with 20 lollipops, but now he only has 12, so he gave Denny 20 - 12 = 8 lollipops.",
        answer="8",
        equation="20 - 12 = 8",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[4].question,
        cot="Shawn got 2 toys each from his mom and dad, so he got 2 * 2 = 4 more, now he will have 5 + 4 = 9 toys.",
        answer="9",
        equation="5 + 2 * 2 = 9",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[5].question,
        cot="5 computers were installed from monday to thursday, so in total 5 * 4 = 20 computers are installed. 9 computers are there in the beginning, so now there are 20 + 9 = 29 computers.",
        answer="29",
        equation="9 + 5 * 4 = 29",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[6].question,
        cot="Michael started with 58 golf balls and lost 23, so he has 58 - 23 = 35. After he lost 2 more, he has 35 - 2 = 33 balls now.",
        answer="33",
        equation="58 - 23 - 2 = 33",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[7].question,
        cot="5 bagels for $3 each should cost 5 * 3 = 15 dollars. Olivia had $23 in the beginning, so now she has 23 - 15 = 8 dollars left.",
        answer="8",
        equation="23 - 5 * 3 = 8",
    ),
]

# Table 30: Alternate Annotator C for MWP
MATH_EXEMPLARS_C: list[Exemplar] = [
    Exemplar(
        question=MATH_EXEMPLARS_A[0].question,
        cot="We start with 15 trees. Later we have 21 trees. The difference must be the number of trees they planted. So, they must have planted 21 - 15 = 6 trees.",
        answer="6",
        equation="21 - 15 = 6",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[1].question,
        cot="There are 3 cars in the parking lot already. 2 more arrive. Now there are 3 + 2 = 5 cars.",
        answer="5",
        equation="3 + 2 = 5",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[2].question,
        cot="Leah had 32 chocolates and Leah's sister had 42. That means there were originally 32 + 42 = 74 chocolates. 35 have been eaten. So in total they still have 74 - 35 = 39 chocolates.",
        answer="39",
        equation="32 + 42 - 35 = 39",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[3].question,
        cot="Jason had 20 lollipops. Since he only has 12 now, he must have given the rest to Denny. The number of lollipops he has given to Denny must have been 20 - 12 = 8 lollipops.",
        answer="8",
        equation="20 - 12 = 8",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[4].question,
        cot="He has 5 toys. He got 2 from mom, so after that he has 5 + 2 = 7 toys. Then he got 2 more from dad, so in total he has 7 + 2 = 9 toys.",
        answer="9",
        equation="5 + 2 + 2 = 9",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[5].question,
        cot="There are 4 days from monday to thursday. 5 computers were added each day. That means in total 4 * 5 = 20 computers were added. There were 9 computers in the beginning, so now there are 9 + 20 = 29 computers.",
        answer="29",
        equation="9 + 4 * 5 = 29",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[6].question,
        cot="Michael initially had 58 balls. He lost 23 on Tuesday, so after that he has 58 - 23 = 35 balls. On Wednesday he lost 2 more so now he has 35 - 2 = 33 balls.",
        answer="33",
        equation="58 - 23 - 2 = 33",
    ),
    Exemplar(
        question=MATH_EXEMPLARS_A[7].question,
        cot="She bought 5 bagels for $3 each. This means she spent 5 * $3 = $15 on the bagels. She had $23 in beginning, so now she has $23 - $15 = $8.",
        answer="8",
        equation="23 - 5 * 3 = 8",
    ),
]

# Table 21: AQuA Algebraic Word Problems (4-shot)
AQUA_EXEMPLARS: list[Exemplar] = [
    Exemplar(
        question="John found that the average of 15 numbers is 40. If 10 is added to each number then the mean of the numbers is?\nAnswer Choices: (a) 50 (b) 45 (c) 65 (d) 78 (e) 64",
        cot="If 10 is added to each number, then the mean of the numbers also increases by 10. So the new mean would be 50.",
        answer="(a)",
    ),
    Exemplar(
        question="If a / b = 3/4 and 8a + 5b = 22, then find the value of a.\nAnswer Choices: (a) 1/2 (b) 3/2 (c) 5/2 (d) 4/2 (e) 7/2",
        cot="If a / b = 3/4, then b = 4a / 3. So 8a + 5(4a / 3) = 22. This simplifies to 8a + 20a / 3 = 22, which means 44a / 3 = 22. So a is equal to 3/2.",
        answer="(b)",
    ),
    Exemplar(
        question="A person is traveling at 20 km/hr and reached his destiny in 2.5 hr then find the distance?\nAnswer Choices: (a) 53 km (b) 55 km (c) 52 km (d) 60 km (e) 50 km",
        cot="The distance that the person traveled would have been 20 km/hr * 2.5 hrs = 50 km.",
        answer="(e)",
    ),
    Exemplar(
        question="How many keystrokes are needed to type the numbers from 1 to 500?\nAnswer Choices: (a) 1156 (b) 1392 (c) 1480 (d) 1562 (e) 1788",
        cot="There are 9 one-digit numbers from 1 to 9. There are 90 two-digit numbers from 10 to 99. There are 401 three-digit numbers from 100 to 500. 9 + 90(2) + 401(3) = 1392.",
        answer="(b)",
    ),
]

# Table 24: CSQA (7-shot)
CSQA_EXEMPLARS: list[Exemplar] = [
    Exemplar(
        question="What do people use to absorb extra ink from a fountain pen? Answer Choices: (a) shirt pocket (b) calligrapher's hand (c) inkwell (d) desk drawer (e) blotter",
        cot="The answer must be an item that can absorb ink. Of the above choices, only blotters are used to absorb ink.",
        answer="(e)",
    ),
    Exemplar(
        question="What home entertainment equipment requires cable? Answer Choices: (a) radio shack (b) substation (c) television (d) cabinet",
        cot="The answer must require cable. Of the above choices, only television requires cable.",
        answer="(c)",
    ),
    Exemplar(
        question="The fox walked from the city into the forest, what was it looking for? Answer Choices: (a) pretty flowers (b) hen house (c) natural habitat (d) storybook",
        cot="The answer must be something in the forest. Of the above choices, only natural habitat is in the forest.",
        answer="(c)",
    ),
    Exemplar(
        question="Sammy wanted to go to where the people were. Where might he go? Answer Choices: (a) populated areas (b) race track (c) desert (d) apartment (e) roadblock",
        cot="The answer must be a place with a lot of people. Of the above choices, only populated areas have a lot of people.",
        answer="(a)",
    ),
    Exemplar(
        question="Where do you put your grapes just before checking out? Answer Choices: (a) mouth (b) grocery cart (c) super market (d) fruit basket (e) fruit market",
        cot="The answer should be the place where grocery items are placed before checking out. Of the above choices, grocery cart makes the most sense for holding grocery items.",
        answer="(b)",
    ),
    Exemplar(
        question="Google Maps and other highway and street GPS services have replaced what? Answer Choices: (a) united states (b) mexico (c) countryside (d) atlas",
        cot="The answer must be something that used to do what Google Maps and GPS services do, which is to give directions. Of the above choices, only atlases are used to give directions.",
        answer="(d)",
    ),
    Exemplar(
        question="Before getting a divorce, what did the wife feel who was doing all the work? Answer Choices: (a) harder (b) anguish (c) bitterness (d) tears (e) sadness",
        cot="The answer should be the feeling of someone getting divorced who was doing all the work. Of the above choices, the closest feeling is bitterness.",
        answer="(c)",
    ),
]

# Table 25: StrategyQA (6-shot)
STRATEGYQA_EXEMPLARS: list[Exemplar] = [
    Exemplar(
        question="Do hamsters provide food for any animals?",
        cot="Hamsters are prey animals. Prey are food for predators. Thus, hamsters provide food for some animals.",
        answer="yes",
    ),
    Exemplar(
        question="Could Brooke Shields succeed at University of Pennsylvania?",
        cot="Brooke Shields went to Princeton University. Princeton University is about as academically rigorous as the University of Pennsylvania. Thus, Brooke Shields could also succeed at the University of Pennsylvania.",
        answer="yes",
    ),
    Exemplar(
        question="Yes or no: Hydrogen's atomic number squared exceeds number of Spice Girls?",
        cot="Hydrogen has an atomic number of 1. 1 squared is 1. There are 5 Spice Girls. Thus, Hydrogen's atomic number squared is less than 5.",
        answer="no",
    ),
    Exemplar(
        question="Yes or no: Is it common to see frost during some college commencements?",
        cot="College commencement ceremonies can happen in December, May, and June. December is in the winter, so there can be frost. Thus, there could be frost at some commencements.",
        answer="yes",
    ),
    Exemplar(
        question="Yes or no: Could a llama birth twice during War in Vietnam (1945-46)?",
        cot="The War in Vietnam was 6 months. The gestation period for a llama is 11 months, which is more than 6 months. Thus, a llama could not give birth twice during the War in Vietnam.",
        answer="no",
    ),
    Exemplar(
        question="Yes or no: Would a pear sink in water?",
        cot="The density of a pear is about 0.6g/cm^3, which is less than water. Objects less dense than water float. Thus, a pear would float.",
        answer="no",
    ),
]

# Table 26: Date Understanding (6-shot)
DATE_EXEMPLARS: list[Exemplar] = [
    Exemplar(
        question="2015 is coming in 36 hours. What is the date one week from today in MM/DD/YYYY?",
        cot="If 2015 is coming in 36 hours, then it is coming in 2 days. 2 days before 01/01/2015 is 12/30/2014, so today is 12/30/2014. So one week from today will be 01/05/2015.",
        answer="01/05/2015",
    ),
    Exemplar(
        question="The first day of 2019 is a Tuesday, and today is the first Monday of 2019. What is the date today in MM/DD/YYYY?",
        cot="If the first day of 2019 was Tuesday, then 01/01/2019 was a Tuesday. Today is the first monday, would be six days later. So today is 01/07/2019.",
        answer="01/07/2019",
    ),
    Exemplar(
        question="The concert was scheduled to be on 06/01/1943, but was delayed by one day to today. What is the date 10 days ago in MM/DD/YYYY?",
        cot="One day after 06/01/1943 is 06/02/1943, so today is 06/02/1943. 10 days before today is 05/23/1943.",
        answer="05/23/1943",
    ),
    Exemplar(
        question="It is 4/19/1969 today. What is the date 24 hours later in MM/DD/YYYY?",
        cot="Today is 04/19/1969. 24 hours later is one day after today, which would be 04/20/1969.",
        answer="04/20/1969",
    ),
    Exemplar(
        question="Jane thought today is 3/11/2002, but today is in fact Mar 12, which is 1 day later. What is the date 24 hours later in MM/DD/YYYY?",
        cot="Today is 03/12/2002. So the date 24 hours later will be 03/13/2002.",
        answer="03/13/2002",
    ),
    Exemplar(
        question="Jane was born on the last day of February in 2001. Today is her 16-year-old birthday. What is the date yesterday in MM/DD/YYYY?",
        cot="The last day of February is the 28th, so Jane was born on 02/28/2001. Today is her 16-year old birthday, so today is 02/28/2017. So yesterday was 02/27/2017.",
        answer="02/27/2017",
    ),
]

# Table 27: Sports Understanding (8-shot)
SPORTS_EXEMPLARS: list[Exemplar] = [
    Exemplar(
        question='Is the following sentence plausible? "Kyle Palmieri was called for slashing."',
        cot="Kyle Palmieri is a hockey player. Being called for slashing is part of hockey.",
        answer="yes",
    ),
    Exemplar(
        question='Is the following sentence plausible? "Joao Moutinho caught the screen pass in the NFC championship."',
        cot="Joao Moutinho is a soccer player. The NFC championship is part of American football, not soccer.",
        answer="no",
    ),
    Exemplar(
        question='Is the following sentence plausible? "Carson Wentz set the pick and roll."',
        cot="Carson Wentz is an American football player. Pick and roll is part of basketball, not football.",
        answer="no",
    ),
    Exemplar(
        question='Is the following sentence plausible? "Jonas Valanciunas beat the buzzer."',
        cot="Jonas Valanciunas is a basketball player. Beating the buzzer is part of basketball.",
        answer="yes",
    ),
    Exemplar(
        question='Is the following sentence plausible? "Jamal Murray was perfect from the line."',
        cot="Jamal Murray is a basketball player. Being perfect from the line is part of basketball.",
        answer="yes",
    ),
    Exemplar(
        question='Is the following sentence plausible? "Sam Darnold passed the puck."',
        cot="Sam Darnold is an American football player. Passing the puck is part of hockey, not American football.",
        answer="no",
    ),
    Exemplar(
        question='Is the following sentence plausible? "Draymond Green threw a touchdown."',
        cot="Draymond Green is a basketball player. Throwing a touchdown is part of football, not basketball.",
        answer="no",
    ),
    Exemplar(
        question='Is the following sentence plausible? "Malcolm Brogdon banked the shot in."',
        cot="Malcolm Brogdon is a basketball player. Banking the shot in is part of basketball.",
        answer="yes",
    ),
]

# Table 22: Last Letter Concatenation (4-shot)
LAST_LETTER_EXEMPLARS: list[Exemplar] = [
    Exemplar(
        question='Take the last letters of the words in "Elon Musk" and concatenate them.',
        cot='The last letter of "Elon" is "n". The last letter of "Musk" is "k". Concatenating them is "nk".',
        answer="nk",
    ),
    Exemplar(
        question='Take the last letters of the words in "Larry Page" and concatenate them.',
        cot='The last letter of "Larry" is "y". The last letter of "Page" is "e". Concatenating them is "ye".',
        answer="ye",
    ),
    Exemplar(
        question='Take the last letters of the words in "Sergey Brin" and concatenate them.',
        cot='The last letter of "Sergey" is "y". The last letter of "Brin" is "n". Concatenating them is "yn".',
        answer="yn",
    ),
    Exemplar(
        question='Take the last letters of the words in "Bill Gates" and concatenate them.',
        cot='The last letter of "Bill" is "l". The last letter of "Gates" is "s". Concatenating them is "ls".',
        answer="ls",
    ),
]

# Table 23: Coin Flip (8-shot)
COIN_FLIP_EXEMPLARS: list[Exemplar] = [
    Exemplar(
        question="A coin is heads up. Ka flips the coin. Sherrie flips the coin. Is the coin still heads up?",
        cot="The coin was flipped by Ka and Sherrie. So the coin was flipped 2 times, which is an even number. The coin started heads up, so after an even number of flips, it will still be heads up.",
        answer="yes",
    ),
    Exemplar(
        question="A coin is heads up. Jamey flips the coin. Teressa flips the coin. Is the coin still heads up?",
        cot="The coin was flipped by Jamey and Teressa. So the coin was flipped 2 times, which is an even number. The coin started heads up, so after an even number of flips, it will still be heads up.",
        answer="yes",
    ),
    Exemplar(
        question="A coin is heads up. Maybelle flips the coin. Shalonda does not flip the coin. Is the coin still heads up?",
        cot="The coin was flipped by Maybelle. So the coin was flipped 1 time, which is an odd number. The coin started heads up, so after an odd number of flips, it will be tails up.",
        answer="no",
    ),
    Exemplar(
        question="A coin is heads up. Millicent does not flip the coin. Conception flips the coin. Is the coin still heads up?",
        cot="The coin was flipped by Conception. So the coin was flipped 1 time, which is an odd number. The coin started heads up, so after an odd number of flips, it will be tails up.",
        answer="no",
    ),
    Exemplar(
        question="A coin is heads up. Sal flips the coin. Raymond does not flip the coin. Is the coin still heads up?",
        cot="The coin was flipped by Sal. So the coin was flipped 1 time, which is an odd number. The coin started heads up, so after an odd number of flips, it will be tails up.",
        answer="no",
    ),
    Exemplar(
        question="A coin is heads up. Conception flips the coin. Kristian does not flip the coin. Is the coin still heads up?",
        cot="The coin was flipped by Conception. So the coin was flipped 1 time, which is an odd number. The coin started heads up, so after an odd number of flips, it will be tails up.",
        answer="no",
    ),
    Exemplar(
        question="A coin is heads up. Inga does not flip the coin. Elanor does not flip the coin. Is the coin still heads up?",
        cot="The coin was flipped by no one. So the coin was flipped 0 times. The coin started heads up, and it was not flipped, so it is still heads up.",
        answer="yes",
    ),
    Exemplar(
        question="A coin is heads up. Ryan flips the coin. Shaunda flips the coin. Is the coin still heads up?",
        cot="The coin was flipped by Ryan and Shaunda. So the coin was flipped 2 times, which is an even number. The coin started heads up, so after an even number of flips, it will still be heads up.",
        answer="yes",
    ),
]

TASK_REGISTRY: dict[str, list[Exemplar]] = {
    "math": MATH_EXEMPLARS_A,
    "aqua": AQUA_EXEMPLARS,
    "csqa": CSQA_EXEMPLARS,
    "strategyqa": STRATEGYQA_EXEMPLARS,
    "date": DATE_EXEMPLARS,
    "sports": SPORTS_EXEMPLARS,
    "last_letter": LAST_LETTER_EXEMPLARS,
    "coin_flip": COIN_FLIP_EXEMPLARS,
}

MATH_ANNOTATORS: dict[str, list[Exemplar]] = {
    "A": MATH_EXEMPLARS_A,
    "B": MATH_EXEMPLARS_B,
    "C": MATH_EXEMPLARS_C,
}

VALID_MODES = {"standard", "cot", "equation_only", "variable_compute", "cot_after_answer"}


def _format_exemplar(ex: Exemplar, mode: str) -> str:
    if mode == "standard":
        return f"Q: {ex.question}\nA: The answer is {ex.answer}."
    if mode == "cot":
        return f"Q: {ex.question}\nA: {ex.cot} The answer is {ex.answer}."
    if mode == "equation_only":
        eq = ex.equation if ex.equation else ex.cot
        return f"Q: {ex.question}\nA: {eq}. The answer is {ex.answer}."
    if mode == "variable_compute":
        dot_len = max(3, len(ex.equation) if ex.equation else min(len(ex.cot) // 4, 24))
        dots = "." * dot_len
        return f"Q: {ex.question}\nA: {dots} The answer is {ex.answer}."
    if mode == "cot_after_answer":
        return f"Q: {ex.question}\nA: The answer is {ex.answer}. Reason: {ex.cot}"
    raise ValueError(f"Unsupported mode: {mode}. Expected one of {sorted(VALID_MODES)}")


def build_prompt(
    task: str,
    question: str,
    mode: str = "cot",
    annotator: str = "A",
    num_shots: int | None = None,
) -> str:
    """Construct a few-shot prompt for the given task, prompting mode, and annotator."""
    if mode not in VALID_MODES:
        raise ValueError(f"Unsupported mode: {mode}. Expected one of {sorted(VALID_MODES)}")
    if task == "math":
        if annotator not in MATH_ANNOTATORS:
            raise ValueError(f"Unknown annotator '{annotator}'. Choose from A, B, C.")
        exemplars = MATH_ANNOTATORS[annotator]
    elif task in TASK_REGISTRY:
        exemplars = TASK_REGISTRY[task]
    else:
        raise ValueError(f"Unknown task '{task}'. Available: {sorted(TASK_REGISTRY)}")

    selected = exemplars[:num_shots] if num_shots is not None else exemplars
    blocks = [_format_exemplar(ex, mode) for ex in selected]
    blocks.append(f"Q: {question}\nA:")
    return "\n\n".join(blocks)
