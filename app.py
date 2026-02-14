from flask import Flask, render_template, request, redirect, url_for
import random

app = Flask(__name__)

ASKER_NAME = "Sabelo"

YES_MESSAGES = [
    "{name}… you just made my whole day 😭💖",
    "Okay {name}, now I’m smiling like an idiot 😌💞",
    "Happy Valentine’s Day, {name} 💘 You’re my favorite.",
    "{name}, you’re the reason this moment feels perfect 🥹✨",
    "I’m so happy you said yes, {name}… like genuinely 💖",
    "{name} + Sabelo = certified cute story 😌💘",
    "Come here 😤💞 I’m claiming my Valentine, {name}.",
    "Now I owe you chocolate and soft vibes 🍫🥰",
    "{name}, you’re my kind of magic ✨💖",
    "I knew it. You’re the one, {name} 😌💍 (jk… unless?)",
]

NO_MESSAGES = [
    "Are you sure? 😢",
    "Think carefully... 💭",
    "Don't break my heart 💔",
    "Please reconsider 🥺",
    "That button is acting weird 👀",

    # 20 extra
    "You clicked the wrong one 😳",
    "That felt illegal.",
    "Try again. But correctly.",
    "That’s not very Valentine of you.",
    "My heart just lagged.",
    "The Yes button is right there 👀",
    "This is getting suspicious.",
    "System error: 'No' not accepted.",
    "Bold choice. Risky. Incorrect.",
    "You're testing my patience 😤",
    "You know this ends the same way.",
    "Resistance is futile.",
    "This is a love app, not a rejection app.",
    "The universe disapproves.",
    "Your mouse slipped. Obviously.",
    "We both know that's not the answer.",
    "Plot twist: the No button lies.",
    "Why fight destiny?",
    "You're prolonging the inevitable.",
    "Just press Yes already 😌",
]

SONGS = ["1.mp3", "2.mp3", "3.mp3", "4.mp3", "5.mp3"]


@app.get("/")
def index():
    return render_template("index.html", asker=ASKER_NAME)


@app.get("/name")
def name():
    return render_template("name.html", asker=ASKER_NAME)


@app.post("/name")
def set_name():
    person = request.form.get("person", "").strip()
    if not person:
        return render_template("name.html", asker=ASKER_NAME, error="Please enter your name.")
    return redirect(url_for("question", person=person))


@app.get("/question")
def question():
    person = request.args.get("person", "").strip()
    if not person:
        return redirect(url_for("name"))
    return render_template(
        "question.html",
        asker=ASKER_NAME,
        person=person,
        no_messages=NO_MESSAGES
    )


@app.post("/yes")
def yes():
    person = request.form.get("person", "").strip() or "you"
    msg = random.choice(YES_MESSAGES).format(name=person)
    song = random.choice(SONGS)
    return render_template("yes.html", asker=ASKER_NAME, person=person, msg=msg, song=song)


if __name__ == "__main__":
    app.run(debug=True)
