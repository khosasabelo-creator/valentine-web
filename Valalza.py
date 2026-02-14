import sys
import random
import os

from PySide6.QtCore import (
    Qt, QPoint, QPropertyAnimation, QEasingCurve,
    QParallelAnimationGroup, QSequentialAnimationGroup,
    QUrl, QTimer
)
from PySide6.QtGui import QCursor
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QLineEdit,
    QVBoxLayout, QMessageBox, QStackedWidget, QGraphicsOpacityEffect, QDialog
)

ASKER_NAME = "Sabelo"
W, H = 600, 400

# avoid repeating the same song twice in a row
LAST_SONG_PATH = None


def make_title(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setAlignment(Qt.AlignCenter)
    f = lbl.font()
    f.setPointSize(20)
    f.setBold(True)
    lbl.setFont(f)
    return lbl


def make_text(text: str, size=12, bold=False) -> QLabel:
    lbl = QLabel(text)
    lbl.setAlignment(Qt.AlignCenter)
    f = lbl.font()
    f.setPointSize(size)
    f.setBold(bold)
    lbl.setFont(f)
    lbl.setWordWrap(True)
    return lbl


class YesDialog(QDialog):
    """One random love message + one random song (1.mp3..5.mp3), no immediate repeats."""
    def __init__(self, parent: QWidget, name: str):
        super().__init__(parent)
        global LAST_SONG_PATH

        self.setWindowTitle("💖")
        self.setModal(True)
        self.setFixedSize(520, 240)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(18)

        messages = [
            f"{name}… you just made my whole day 😭💖",
            f"Okay {name}, now I’m smiling like an idiot 😌💞",
            f"Happy Valentine’s Day, {name} 💘 You’re my favorite.",
            f"{name}, you’re the reason this moment feels perfect 🥹✨",
            f"I’m so happy you said yes, {name}… like genuinely 💖",
            f"{name} + {ASKER_NAME} = certified cute story 😌💘",
            f"Come here 😤💞 I’m claiming my Valentine, {name}.",
            f"Now I owe you chocolate and soft vibes 🍫🥰",
            f"{name}, you’re my kind of magic ✨💖",
            f"I knew it. You’re the one, {name} 😌💍 (jk… unless?)",
        ]

        self.label = make_text(random.choice(messages), 16, True)

        self.close_btn = QPushButton("Aww 🥰")
        self.close_btn.setFixedHeight(42)
        self.close_btn.setFixedWidth(160)
        self.close_btn.clicked.connect(self.accept)

        layout.addWidget(self.label)
        layout.addWidget(self.close_btn, alignment=Qt.AlignCenter)

        # Music
        self.audio = QAudioOutput(self)
        self.player = QMediaPlayer(self)
        self.player.setAudioOutput(self.audio)
        self.audio.setVolume(0.4)

        folder = os.path.dirname(os.path.abspath(__file__))
        songs = []
        for i in range(1, 6):
            p = os.path.join(folder, f"{i}.mp3")
            if os.path.exists(p):
                songs.append(p)

        if songs:
            if len(songs) > 1 and LAST_SONG_PATH in songs:
                choices = [s for s in songs if s != LAST_SONG_PATH]
            else:
                choices = songs

            chosen = random.choice(choices)
            LAST_SONG_PATH = chosen
            self.player.setSource(QUrl.fromLocalFile(chosen))
            self.player.play()

    def closeEvent(self, event):
        self.player.stop()
        super().closeEvent(event)


class AnimatedStack(QStackedWidget):
    """StackedWidget with fade+slide transitions."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._anim_running = False

    def setCurrentIndexAnimated(self, idx: int, direction: int = 1):
        if self._anim_running or idx == self.currentIndex():
            self.setCurrentIndex(idx)
            return

        self._anim_running = True

        old = self.currentWidget()
        new = self.widget(idx)

        for w in (old, new):
            if w.graphicsEffect() is None:
                eff = QGraphicsOpacityEffect(w)
                eff.setOpacity(1.0)
                w.setGraphicsEffect(eff)

        old_eff = old.graphicsEffect()
        new_eff = new.graphicsEffect()

        new.setGeometry(self.rect())
        new.raise_()
        new.show()

        offset = QPoint(int(self.width() * 0.25) * direction, 0)
        new.move(new.pos() + offset)

        fade_out = QPropertyAnimation(old_eff, b"opacity")
        fade_out.setDuration(260)
        fade_out.setStartValue(1.0)
        fade_out.setEndValue(0.0)
        fade_out.setEasingCurve(QEasingCurve.InOutQuad)

        fade_in = QPropertyAnimation(new_eff, b"opacity")
        fade_in.setDuration(260)
        fade_in.setStartValue(0.0)
        fade_in.setEndValue(1.0)
        fade_in.setEasingCurve(QEasingCurve.InOutQuad)

        slide_old = QPropertyAnimation(old, b"pos")
        slide_old.setDuration(260)
        slide_old.setStartValue(old.pos())
        slide_old.setEndValue(old.pos() - offset)
        slide_old.setEasingCurve(QEasingCurve.InOutQuad)

        slide_new = QPropertyAnimation(new, b"pos")
        slide_new.setDuration(260)
        slide_new.setStartValue(new.pos())
        slide_new.setEndValue(self.rect().topLeft())
        slide_new.setEasingCurve(QEasingCurve.InOutQuad)

        group = QParallelAnimationGroup(self)
        group.addAnimation(fade_out)
        group.addAnimation(slide_old)
        group.addAnimation(fade_in)
        group.addAnimation(slide_new)

        def finish():
            self.setCurrentIndex(idx)
            old_eff.setOpacity(1.0)
            old.move(self.rect().topLeft())
            new.move(self.rect().topLeft())
            self._anim_running = False

        group.finished.connect(finish)
        group.start()


class Screen1(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(28)

        self.title = make_title(f"✉ Special Message from {ASKER_NAME} ✉")
        self.open_btn = QPushButton("Open Message ✉")
        self.open_btn.setFixedHeight(44)

        layout.addWidget(self.title)
        layout.addWidget(self.open_btn, alignment=Qt.AlignCenter)


class Screen2(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(14)

        self.prompt = make_text("Please enter your name:", size=14)

        self.name_in = QLineEdit()
        self.name_in.setFixedWidth(280)
        self.name_in.setFixedHeight(36)
        self.name_in.setPlaceholderText("Your name")

        self.cont_btn = QPushButton("Continue 💌")
        self.cont_btn.setFixedHeight(44)
        self.cont_btn.setFixedWidth(180)

        layout.addWidget(self.prompt)
        layout.addWidget(self.name_in, alignment=Qt.AlignCenter)
        layout.addSpacing(8)
        layout.addWidget(self.cont_btn, alignment=Qt.AlignCenter)


class Screen3(QWidget):
    def __init__(self):
        super().__init__()

        outer = QVBoxLayout(self)
        outer.setAlignment(Qt.AlignCenter)
        outer.setSpacing(12)

        self.question = make_text("...", size=16, bold=True)
        self.signature = make_text(f"— {ASKER_NAME}", size=12)

        self.status = make_text("", size=12)
        self.status.setMinimumHeight(24)

        # Button area for dodge animations
        self.btn_area = QWidget()
        self.btn_area.setFixedSize(460, 90)

        self.yes_btn = QPushButton("Yes 💖", self.btn_area)
        self.no_btn = QPushButton("No 🙈", self.btn_area)
        self.yes_btn.setFixedSize(120, 44)
        self.no_btn.setFixedSize(120, 44)

        outer.addWidget(self.question)
        outer.addWidget(self.signature)
        outer.addWidget(self.status)
        outer.addSpacing(8)
        outer.addWidget(self.btn_area, alignment=Qt.AlignCenter)

        self._no_dead = False
        self._no_attempts = 0

        # YES grow timer after NO is gone
        self._yes_grow_timer = QTimer(self)
        self._yes_grow_timer.setInterval(200)
        self._yes_grow_timer.timeout.connect(self._grow_yes)

        self.reset_buttons()

    def reset_buttons(self):
        self._no_dead = False
        self._no_attempts = 0
        self.status.setText("")

        # stop growth and restore YES inside btn_area
        self._yes_grow_timer.stop()
        if self.yes_btn.parent() is not self.btn_area:
            self.yes_btn.setParent(self.btn_area)
            self.yes_btn.show()
        self.yes_btn.setEnabled(True)
        self.yes_btn.setFixedSize(120, 44)

        # restore NO
        self.no_btn.setText("No 🙈")
        self.no_btn.setEnabled(True)
        self.no_btn.show()
        self.no_btn.setStyleSheet("")
        if self.no_btn.graphicsEffect() is not None:
            self.no_btn.graphicsEffect().setOpacity(1.0)

        # center pair inside btn_area
        gap = 18
        total = self.yes_btn.width() + gap + self.no_btn.width()
        left = (self.btn_area.width() - total) // 2
        y = (self.btn_area.height() - self.yes_btn.height()) // 2
        self.yes_btn.move(left, y)
        self.no_btn.move(left + self.yes_btn.width() + gap, y)

        self.yes_btn.raise_()
        self.no_btn.raise_()

    def set_question(self, name: str):
        self.question.setText(f"{name}, will you be my Valentine? 💘")

    def no_clicked(self):
        if self._no_dead:
            return

        self._no_attempts += 1

        # Attempts 1–10: dodge + status text
        if self._no_attempts <= 10:
            self.status.setText(random.choice([
                "Are you sure? 😢",
                "Think carefully... 💭",
                "Don't break my heart 💔",
                "Please reconsider 🥺",
                "That button is acting weird 👀",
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
            ]))
            self._dodge_no()
            return

        # Attempt 11: shake -> fall -> fade, then start YES growth
        self.status.setText("")
        self.no_btn.setText("No 💔")
        self._fall_no_then_grow_yes()

    def _dodge_no(self):
        area_w = self.btn_area.width()
        area_h = self.btn_area.height()

        yes_rect = self.yes_btn.geometry()
        bw, bh = self.no_btn.width(), self.no_btn.height()

        mouse_local = self.btn_area.mapFromGlobal(QCursor.pos())
        cur = self.no_btn.pos()
        no_center = QPoint(cur.x() + bw // 2, cur.y() + bh // 2)

        dx = no_center.x() - mouse_local.x()
        dy = no_center.y() - mouse_local.y()

        if dx == 0 and dy == 0:
            dx, dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])

        mag = max(1, int((dx * dx + dy * dy) ** 0.5))
        ux = dx / mag
        uy = dy / mag

        dist = 120 + (self._no_attempts * 10)
        jitter = random.randint(-40, 40)

        tx = int(cur.x() + ux * dist + (-uy) * jitter)
        ty = int(cur.y() + uy * dist + (ux) * jitter)

        pad = 6
        tx = max(pad, min(tx, area_w - bw - pad))
        ty = max(pad, min(ty, area_h - bh - pad))

        def rect_at(x, y):
            r = self.no_btn.geometry()
            r.moveTo(x, y)
            return r

        tries = 0
        while rect_at(tx, ty).intersects(yes_rect) and tries < 25:
            jitter = random.randint(-80, 80)
            tx = int(cur.x() + ux * dist + (-uy) * jitter)
            ty = int(cur.y() + uy * dist + (ux) * jitter)
            tx = max(pad, min(tx, area_w - bw - pad))
            ty = max(pad, min(ty, area_h - bh - pad))
            tries += 1

        anim = QPropertyAnimation(self.no_btn, b"pos", self)
        anim.setDuration(260)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.setStartValue(self.no_btn.pos())
        anim.setEndValue(QPoint(tx, ty))
        anim.start()
        self._last_no_anim = anim

    def _reparent_yes_to_screen(self):
        # Keep same visual position while moving parents (btn_area -> Screen3)
        top_left_in_screen = self.btn_area.mapTo(self, self.yes_btn.pos())

        self.yes_btn.setParent(self)
        self.yes_btn.show()
        self.yes_btn.raise_()

        self.yes_btn.setGeometry(
            top_left_in_screen.x(),
            top_left_in_screen.y(),
            self.yes_btn.width(),
            self.yes_btn.height()
        )

    def _fall_no_then_grow_yes(self):
        if self._no_dead:
            return

        self._no_dead = True
        self.no_btn.setEnabled(False)

        # SHAKE
        start = self.no_btn.pos()
        shake = QSequentialAnimationGroup(self)
        for dx in (-7, 7, -6, 6, -4, 4, -2, 2, 0):
            a = QPropertyAnimation(self.no_btn, b"pos", self)
            a.setDuration(35)
            a.setStartValue(self.no_btn.pos())
            a.setEndValue(QPoint(start.x() + dx, start.y()))
            a.setEasingCurve(QEasingCurve.Linear)
            shake.addAnimation(a)

        # FALL + FADE
        if self.no_btn.graphicsEffect() is None:
            eff = QGraphicsOpacityEffect(self.no_btn)
            eff.setOpacity(1.0)
            self.no_btn.setGraphicsEffect(eff)
        eff = self.no_btn.graphicsEffect()

        fall = QPropertyAnimation(self.no_btn, b"pos", self)
        fall.setDuration(900)
        fall.setEasingCurve(QEasingCurve.InQuad)
        fall.setStartValue(self.no_btn.pos())
        fall.setEndValue(QPoint(self.no_btn.x(), self.btn_area.height() + 140))

        fade = QPropertyAnimation(eff, b"opacity", self)
        fade.setDuration(900)
        fade.setEasingCurve(QEasingCurve.InQuad)
        fade.setStartValue(1.0)
        fade.setEndValue(0.0)

        fall_group = QParallelAnimationGroup(self)
        fall_group.addAnimation(fall)
        fall_group.addAnimation(fade)

        seq = QSequentialAnimationGroup(self)
        seq.addAnimation(shake)
        seq.addAnimation(fall_group)

        def done():
            self.no_btn.hide()
            self._start_yes_growth()

        seq.finished.connect(done)
        seq.start()
        self._last_no_seq = seq

    def _start_yes_growth(self):
        self._reparent_yes_to_screen()   # crucial: prevent clipping
        self._yes_grow_timer.start()

    def _grow_yes(self):
        # Grow YES until it fills Screen3
        g = self.yes_btn.geometry()

        step_w = 40
        step_h = 28

        new_w = g.width() + step_w
        new_h = g.height() + step_h

        max_w = self.width()
        max_h = self.height()

        if new_w >= max_w and new_h >= max_h:
            new_w, new_h = max_w, max_h
            self._yes_grow_timer.stop()

        self.yes_btn.setGeometry(
            (max_w - new_w) // 2,
            (max_h - new_h) // 2,
            new_w,
            new_h
        )
        self.yes_btn.raise_()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Special Message ✉")
        self.setFixedSize(W, H)

        self.stack = AnimatedStack()
        self.setCentralWidget(self.stack)

        self.s1 = Screen1()
        self.s2 = Screen2()
        self.s3 = Screen3()

        self.stack.addWidget(self.s1)
        self.stack.addWidget(self.s2)
        self.stack.addWidget(self.s3)

        self.s1.open_btn.clicked.connect(self.go2)
        self.s2.cont_btn.clicked.connect(self.go3)
        self.s2.name_in.returnPressed.connect(self.go3)

        self.s3.yes_btn.clicked.connect(self.yes)
        self.s3.no_btn.clicked.connect(self.s3.no_clicked)

    def go2(self):
        self.stack.setCurrentIndexAnimated(1, direction=1)
        self.s2.name_in.setFocus()

    def go3(self):
        name = self.s2.name_in.text().strip()
        if not name:
            QMessageBox.information(self, "Wait", "Please enter your name first 😊")
            return
        self.s3.reset_buttons()
        self.s3.set_question(name)
        self.stack.setCurrentIndexAnimated(2, direction=1)

    def yes(self):
        name = self.s2.name_in.text().strip() or "you"
        dlg = YesDialog(self, name=name)
        dlg.exec()

        # reset and return to start
        self.s2.name_in.clear()
        self.stack.setCurrentIndexAnimated(0, direction=-1)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
