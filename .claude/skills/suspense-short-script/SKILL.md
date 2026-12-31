---
name: suspense-short-script
description: Writes and analyses scripts for Hinglish suspense Shorts, about 60 seconds long (70 to 80 when the suspense earns it), with family characters, a two-choice question, a real safety lesson (or a full educational mode for YouTube's Education category) and a twist nobody sees coming. Use it whenever the user gives a topic, title or idea for a suspense, horror, thriller or safety story Short or Reel ("script for lift ruk gayi", "raat ko gas ki smell wali story", "1 minute script", "iska script likho"), and whenever they paste or point to a script and ask to check, analyse, score, fix, shorten or add suspense to it, or want it more educational, or say the suspense is dying, the twist is too early or the ending is weak. Also use it to pull the story formula out of a reference Short. Use it even if they never say "skill". Not for news explainers, motivational talk or product ads.
---

# Suspense Short script

Two jobs: **write** a script from a topic, or **analyse** a script and repair it. Both rest on one idea.

## The one idea: protect the belief

A viewer keeps watching because they believe something, and the ending proves it wrong. So before anything else, decide two sentences:

- **Belief:** what the viewer should think is happening. ("A kind neighbour above is helping them out.")
- **Secret:** what is really happening. ("Nobody has lived on that floor for six months.")

Everything before the reveal has to feed the belief. That includes things that are not dialogue: scary music, a "???" speaker name, grey skin, a red filter, an "is he real?" caption, a title or thumbnail that says too much. Each of these tells the viewer the answer early, and then the twist only confirms what they knew. This is the mistake that costs the most, and it is easy to make, because spooky decoration feels like suspense while you write it. Suspense is the opposite: the viewer relaxes, and is wrong.

The reveal belongs in the last 10 to 15 percent (after about 0:52 in a 60 second Short). With a cliffhanger after it, it may come a little earlier, at about 80 percent, because the last seconds then open a new question.

## How long: 60 seconds, or 70 to 80

Start from 60. Go to 70 to 80 only when the story has more suspense to build, not more to explain. A longer script has earned its seconds when both are true:

- **The extra beat changes what the viewer believes or fears.** A second sign that seems to prove the belief, a clue the child notices and the adults wave away, a choice that gets harder. A beat that repeats the same fear, or explains, is cut instead.
- **It ends on a cliffhanger:** after the reveal one new, bigger question opens, in one line or one picture, and the Short stops there. ("Chautha floor band hai" is the reveal. The lift starting to move up by itself, to 4, is the cliffhanger.) The story's own question must still be answered, or viewers feel cheated. The new question belongs to the next story.

Where to put the time: 5 to 8 seconds more in the calm before the reveal or in the planting of the belief, 5 to 8 seconds for the cliffhanger. The hook does not get longer. About 145 to 170 spoken words with 10 to 13 seconds of action. If the user names a length, theirs wins. Say in one line which length you chose and why.

`references/example-lift.md` shows the same story with the secret leaked and then repaired. Read it before your first script in a conversation.

## Job 1: write from a topic

1. **Find the everyday fear in the topic** and a choice with two answers that both sound sensible ("Gate khologe ya wait?"). If one answer is obviously stupid, viewers feel nothing. If the user gave a title, keep its idea, and fix its Hindi if it sounds wrong, saying so.
2. **Check the safety facts first**, with a web search, because the solution comes from them and people may copy what they see. Prefer official or expert sources. If you find no official Indian source, say so and do not credit the advice to one. Do not invent numbers, laws or helplines. For a phone number on screen use a dummy such as 98XX0 114XX, except for real public helplines you have verified (112 and the like).
3. **Write belief and secret**, then the double-meaning lines: one or two things said early that sound kind or normal, and turn frightening after the reveal ("Main yahin upar rehta hoon"). This is what makes people watch again.
4. **Build the beats** (times for 60 seconds; for 70 to 80 see above):

   | Time | Beat | Its job |
   |---|---|---|
   | 0:00-0:03 | Trouble has already started | No greeting, no introduction, no narrator |
   | 0:03-0:12 | The choice | One person wants the quick way, one warns |
   | 0:12-0:20 | The first solution fails or is slow | Alarm dead, phone at 4 percent |
   | 0:20-0:35 | Help arrives | The belief is planted. Everybody relaxes |
   | 0:35-0:42 | False climax | A real danger strikes and passes. It must have an ordinary explanation. It makes the viewer think the big scare is over |
   | 0:42-0:52 | Calm | The right choice was made. Thank-yous. Smiles |
   | 0:52-0:58 | Reveal | One plain sentence from somebody who does not know it is frightening. No explanation after it |
   | 0:58-1:01 | Last image | A line from earlier comes back with its new meaning. Black |
   | (+5 to 8 s) | Cliffhanger, longer scripts only | One new question, shown and not explained. Cut in the middle of the movement |

   The order matters more than the exact seconds. The false climax is what lets the real one land.
5. **Write the dialogue.** Natural spoken Hinglish in Latin letters. Lines of 12 words or fewer, because captions and lip movement need short lines. Everybody talks like themselves: a child blurts, an uncle boasts, Dadi blesses. One small joke is welcome after the false climax. Do not describe in words what the picture already shows.
6. **Measure it** with the checker and fix what it flags:

   ```bash
   python3 scripts/check_script.py script.md --target 60-80 --action 11 --reveal 0:54 --secret "koi nahi rehta,chhe mahine,khaali"
   ```
   Write the length line from what the checker prints, not from a guess.
   `--secret` takes words that would give the answer away; it finds them if they come before the reveal. `--target` takes one length (60) or a range (60-80). `--action` is seconds without speech. No shell available? Count the spoken words: about 125 for a 60 second Short with 10 seconds of action, about 160 for 75.
7. **Read it once as a stranger** who sees only one row at a time. After each row ask what they believe now. If the secret crosses their mind before the reveal, change that row.

### What to hand over

Use this shape, so scripts can be compared and the frames can be drawn straight from the table:

```
# <Title in Hinglish>
Length: about N seconds (N spoken words + N seconds of action)
Belief: ... / Secret: ...          (one line each)
Question on screen: `... ya ...?`
Cliffhanger: ...                   (only if there is one)

| Time | On screen | Dialogue |     (12 to 16 rows; **Name:** line; <br> between speakers)

## Why the ending works            (2 or 3 points: false climax, double-meaning lines)
## The safety message is real      (sources as links, or say what could not be confirmed)
## Looks                           (only if the project uses special looks)
```

Save it as a file if the project keeps scripts in files. A script is text: do not start voices, images or renders that cost credits because a script was approved. Ask for those separately.

## Job 2: analyse a script

Read `references/analysis.md` and follow it. In short: run the checker, walk through the script row by row writing down what the viewer believes, find every leak, score it, then give the three most useful fixes **and the repaired rows**. People who ask for analysis want a better script at the end, not only a mark.

For a video link instead of a text: get its transcript, and watch it if a tool for that is available (say the cost first if it costs credits). Take the formula, never the characters, lines or shots. Say which parts you did not see.

## Educational mode

When the user wants the Short to teach something, asks for the Education category, or says "educational", "seekh" or "jaankari", read `references/education.md` as well. The belief and the secret stay exactly as protected. What changes: 3 or 4 checked steps are used by the characters when they need them, and the twist breaks a rule the viewer has just learned.

## House rules

- **Original always.** Study channels, never copy their characters, names, scripts or shots.
- **Safe to watch and to copy.** No blood, no method for hurting anyone, nobody rewarded for the dangerous choice. The person who waits, calls or tells an adult is right. The description says: "Kahani fictional, safety advice asli."
- **The culprit is a person or a mystery, never a community.** No religion, caste, region or job is shown as the threat.
- **Special looks are spices.** For this user's own series (cast, building, Sirf Laal, CCTV) read `references/series.md`. Skip it for other projects.
- Answer in the user's language. Scripts stay in Hinglish unless they ask for something else.
