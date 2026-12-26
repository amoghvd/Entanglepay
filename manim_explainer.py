"""EntanglePay Presence Shield - Manim explainer (GenHacks demo).
Style matches redesigned site: ivory paper, ink, deep emerald, brass.
Render: manim render -qm --format=mp4 manim_explainer.py EntanglePayExplainer
"""
from manim import *

config.pixel_width = 1280
config.pixel_height = 720
config.frame_rate = 30
config.background_color = "#f4efe4"

IVORY = "#f4efe4"
PAPER = "#ede5d3"
INK = "#141712"
MUTED = "#3d4238"
EMERALD = "#0c4a34"
EMERALD2 = "#0c6b4a"
BRASS = "#a87c2a"
BRASS2 = "#c49a45"
RED = "#9e2b1e"
LINE = "#c9bfa4"
SERIF = "Noto Serif"
SANS = "DejaVu Sans"
MONO = "DejaVu Sans Mono"


def T(s, size=30, color=INK, font=SERIF, weight=NORMAL, slant=NORMAL):
    return Text(s, font=font, font_size=size, color=color, weight=weight, slant=slant)


def kicker(s):
    return T(s.upper(), 17, BRASS, MONO).to_edge(UP, buff=0.45)


def caption(s):
    c = T(s, 25, MUTED, SANS)
    if c.width > 12.2:
        c.scale_to_fit_width(12.2)
    return c.to_edge(DOWN, buff=0.42)


def rule(w=11.5, color=LINE):
    return Line(LEFT * w / 2, RIGHT * w / 2, color=color, stroke_width=1.6)


def orb(label, color, r=0.52):
    c = Circle(radius=r, color=color, stroke_width=3)
    c.set_fill(color, opacity=0.14)
    dot = Dot(radius=0.09, color=color)
    lab = T(label, 19, color, MONO).next_to(c, DOWN, buff=0.18)
    return VGroup(c, dot, lab)


class EntanglePayExplainer(Scene):
    def construct(self):
        self.scene_title()
        self.scene_problem()
        self.scene_e91()
        self.scene_qber()
        self.scene_presence()
        self.scene_close()

    # 1 -----------------------------------------------------------------
    def scene_title(self):
        k = kicker("GenHacks  ·  Cybersecurity")
        r1 = rule().next_to(k, DOWN, buff=0.22)
        title = VGroup(
            T("EntanglePay", 74, INK, SERIF, BOLD),
            T("Presence Shield", 74, EMERALD, SERIF, BOLD, ITALIC),
        ).arrange(DOWN, buff=0.08).move_to(UP * 0.95)
        sub = T("Money moves only when you and physics agree.", 31, MUTED, SERIF, NORMAL, ITALIC)
        sub.next_to(title, DOWN, buff=0.45)
        a = orb("CUSTOMER", EMERALD).move_to(LEFT * 2.2 + DOWN * 1.85)
        b = orb("BANK", BRASS).move_to(RIGHT * 2.2 + DOWN * 1.85)
        link = DashedLine(a[0].get_right(), b[0].get_left(), color=BRASS2, stroke_width=2.5)
        cap = caption("Two layers: a quantum key, and your trusted place.")
        self.play(FadeIn(k), Create(r1), run_time=0.8)
        self.play(Write(title[0]), run_time=1.1)
        self.play(FadeIn(title[1], shift=UP * 0.2), FadeIn(sub), run_time=0.9)
        self.play(FadeIn(a), FadeIn(b), Create(link), FadeIn(cap), run_time=1.0)
        self.play(a[0].animate.scale(1.12), b[0].animate.scale(1.12), rate_func=there_and_back, run_time=0.9)
        self.wait(1.4)
        self.play(FadeOut(VGroup(k, r1, title, sub, a, b, link, cap)), run_time=0.6)

    # 2 -----------------------------------------------------------------
    def scene_problem(self):
        k = kicker("The problem")
        head = T("A stolen password should not\nmove money from anywhere.", 44, INK, SERIF, BOLD)
        head.move_to(UP * 1.75)
        card = RoundedRectangle(width=5.6, height=2.5, corner_radius=0.12,
                                color=INK, stroke_width=2.2).set_fill("#fffdf6", 1)
        card.move_to(DOWN * 0.85)
        rows = VGroup(
            T("Balance        CA$48,265", 25, MUTED, MONO),
            T("Transfer       CA$15,000", 25, INK, MONO, BOLD),
            T("Password       ••••••••  ✓", 25, RED, MONO),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(card)
        stamp = T("ANYWHERE?", 30, RED, MONO, BOLD).rotate(-0.16)
        stamp.move_to(card.get_corner(UR) + LEFT * 0.7 + DOWN * 0.25)
        box = SurroundingRectangle(stamp, color=RED, stroke_width=2.5, buff=0.12).rotate(-0.16)
        cap = caption("Today, whoever holds the password holds the money.")
        self.play(FadeIn(k), FadeIn(head, shift=UP * 0.2), run_time=1.0)
        self.play(Create(card), FadeIn(rows), run_time=1.0)
        self.wait(1.2)
        self.play(FadeIn(VGroup(stamp, box), scale=1.5), FadeIn(cap), run_time=0.7)
        self.wait(2.2)
        self.play(FadeOut(VGroup(k, head, card, rows, stamp, box, cap)), run_time=0.6)

    # 3 -----------------------------------------------------------------
    def scene_e91(self):
        k = kicker("Layer i  ·  E91 quantum key")
        head = T("Entangled pairs, measured in random bases.", 40, INK, SERIF, BOLD)
        head.move_to(UP * 2.55)
        src = VGroup(
            Circle(radius=0.42, color=BRASS, stroke_width=3).set_fill(BRASS, 0.15),
            T("SOURCE", 17, BRASS, MONO),
        )
        src[1].next_to(src[0], DOWN, buff=0.15)
        src.move_to(UP * 0.75)
        a = orb("CUSTOMER", EMERALD).move_to(LEFT * 4.3 + DOWN * 0.55)
        b = orb("BANK", EMERALD).move_to(RIGHT * 4.3 + DOWN * 0.55)
        la = DashedLine(src[0].get_left(), a[0].get_top(), color=BRASS2, stroke_width=2.2)
        lb = DashedLine(src[0].get_right(), b[0].get_top(), color=BRASS2, stroke_width=2.2)
        cap = caption("Each pair is split: one qubit to the customer, one to the bank.")
        self.play(FadeIn(k), FadeIn(head), run_time=0.9)
        self.play(FadeIn(src), FadeIn(a), FadeIn(b), Create(la), Create(lb), FadeIn(cap), run_time=1.1)
        self.wait(1.4)

        # basis table + sifting
        bases_a = ["Z", "X", "Z", "Z", "X", "X", "Z", "X"]
        bases_b = ["Z", "Z", "X", "Z", "X", "Z", "Z", "X"]
        bits =     ["1", "·", "·", "0", "1", "·", "0", "1"]
        def row(label, vals, y):
            lab = T(label, 20, MUTED, MONO).move_to(LEFT * 4.6 + UP * y)
            cells = VGroup()
            for i, v in enumerate(vals):
                keep = bases_a[i] == bases_b[i]
                col = EMERALD if keep else "#b7ab8d"
                cells.add(T(v, 27, col, MONO, BOLD).move_to(LEFT * 3.1 + RIGHT * i * 0.88 + UP * y))
            return VGroup(lab, cells)
        ra = row("Customer", bases_a, -1.55)
        rb = row("Bank    ", bases_b, -2.15)
        cap2 = caption("Both pick Z or X at random. Matching bases are kept — that is sifting.")
        self.play(FadeOut(cap), FadeIn(ra), FadeIn(rb), FadeIn(cap2), run_time=1.0)
        self.wait(2.0)
        rk = row("Key bits", bits, -2.78)
        cap3 = caption("The kept results form a shared key nobody transmitted.")
        self.play(FadeOut(cap2), FadeIn(rk, shift=UP * 0.15), FadeIn(cap3), run_time=1.0)
        self.wait(2.4)
        self.play(FadeOut(VGroup(k, head, src, a, b, la, lb, ra, rb, rk, cap3)), run_time=0.6)

    # 4 -----------------------------------------------------------------
    def scene_qber(self):
        k = kicker("The disturbance check  ·  QBER")
        head = T("Eavesdropping leaves fingerprints.", 42, INK, SERIF, BOLD)
        head.move_to(UP * 2.55)
        base_y = -1.9
        axis = Line(LEFT * 4.6 + UP * base_y, RIGHT * 4.6 + UP * base_y, color=INK, stroke_width=2)
        limit_y = base_y + 11 * 0.105
        limit = DashedLine(LEFT * 4.6 + UP * limit_y, RIGHT * 4.6 + UP * limit_y,
                           color=RED, stroke_width=2.2)
        limit_lab = T("11% limit", 20, RED, MONO, BOLD).next_to(limit, RIGHT, buff=0.15)

        def bar(x, pct, color, label, verdict):
            h = pct * 0.105
            r = Rectangle(width=1.5, height=h, color=color, stroke_width=2)
            r.set_fill(color, 0.85).move_to(RIGHT * x + UP * (base_y + h / 2))
            pct_t = T(f"~{pct}%", 40, color, SERIF, BOLD).next_to(r, UP, buff=0.18)
            lab = T(label, 21, MUTED, MONO).move_to(RIGHT * x + UP * (base_y - 0.38))
            ver = T(verdict, 23, color, MONO, BOLD).move_to(RIGHT * x + UP * (base_y - 0.82))
            return VGroup(r, pct_t, lab, ver)

        clean = bar(-2.4, 2, EMERALD2, "CLEAN KEY", "ACCEPTED")
        eve = bar(2.4, 28, RED, "EAVESDROPPER", "REJECTED")
        cap = caption("A sample is sacrificed to estimate the error rate, QBER.")
        cap2 = caption("Intercept the qubits and QBER jumps past 11%. The key is refused.")
        self.play(FadeIn(k), FadeIn(head), Create(axis), FadeIn(cap), run_time=1.0)
        self.play(GrowFromEdge(clean[0], DOWN), FadeIn(clean[1:]), run_time=0.9)
        self.wait(1.3)
        self.play(Create(limit), FadeIn(limit_lab), FadeOut(cap), FadeIn(cap2), run_time=0.8)
        self.play(GrowFromEdge(eve[0], DOWN), FadeIn(eve[1:]), run_time=1.1)
        self.wait(2.6)
        self.play(FadeOut(VGroup(k, head, axis, limit, limit_lab, clean, eve, cap2)), run_time=0.6)

    # 5 -----------------------------------------------------------------
    def scene_presence(self):
        k = kicker("Layer ii  ·  Trusted place")
        head = T("The key is clean. Are you home?", 42, INK, SERIF, BOLD)
        head.move_to(UP * 2.55)
        centre = LEFT * 1.6 + DOWN * 0.55
        fence = Circle(radius=1.75, color=EMERALD, stroke_width=3).move_to(centre)
        fence.set_fill(EMERALD, 0.07)
        ring = Circle(radius=1.15, color=LINE, stroke_width=1.5).move_to(centre)
        home = VGroup(Dot(centre, radius=0.09, color=EMERALD),
                      T("REGISTERED PLACE", 18, EMERALD, MONO).next_to(fence, DOWN, buff=0.22))
        inside = Dot(centre + RIGHT * 0.65 + UP * 0.45, radius=0.13, color=EMERALD2)
        in_lab = T("inside  →  authorised", 24, EMERALD, SANS, BOLD)
        in_lab.move_to(RIGHT * 3.15 + UP * 0.35)
        outside = Dot(RIGHT * 3.9 + DOWN * 1.35, radius=0.13, color=RED)
        cross = VGroup(Line(outside.get_center() + UL * 0.22, outside.get_center() + DR * 0.22,
                            color=RED, stroke_width=4),
                       Line(outside.get_center() + UR * 0.22, outside.get_center() + DL * 0.22,
                            color=RED, stroke_width=4))
        out_lab = T("outside  →  blocked", 24, RED, SANS, BOLD)
        out_lab.next_to(outside, LEFT, buff=0.35)
        cap = caption("Even with a clean key, the transfer needs your trusted place.")
        self.play(FadeIn(k), FadeIn(head), run_time=0.9)
        self.play(Create(fence), Create(ring), FadeIn(home), FadeIn(cap), run_time=1.1)
        self.play(FadeIn(inside, scale=2), FadeIn(in_lab), run_time=0.8)
        self.wait(1.2)
        self.play(FadeIn(outside, scale=2), Create(cross), FadeIn(out_lab), run_time=0.8)
        self.wait(2.4)
        self.play(FadeOut(VGroup(k, head, fence, ring, home, inside, in_lab,
                                 outside, cross, out_lab, cap)), run_time=0.6)

    # 6 -----------------------------------------------------------------
    def scene_close(self):
        k = kicker("Three verdicts")
        rows_data = [
            ("Trusted place, clean key", "AUTHORISED", EMERALD2),
            ("Wrong place, clean key", "BLOCKED", RED),
            ("Eavesdropper, QBER ~28%", "BLOCKED", RED),
        ]
        rows = VGroup()
        for i, (label, verdict, color) in enumerate(rows_data):
            y = 1.75 - i * 0.95
            lab = T(label, 30, INK, SERIF).move_to(LEFT * 2.1 + UP * y)
            ver = T(verdict, 26, color, MONO, BOLD).move_to(RIGHT * 3.9 + UP * y)
            ln = rule(10.6).move_to(UP * (y - 0.47))
            rows.add(VGroup(lab, ver, ln))
        honest = T("Built on Qiskit Aer, with an optional IBM Quantum hardware path.\n"
                   "Both qubits sit on the same simulator or chip — an honest prototype,\n"
                   "not production banking.", 25, MUTED, SANS)
        honest.move_to(DOWN * 1.85)
        end = T("EntanglePay Presence Shield", 30, EMERALD, SERIF, BOLD, ITALIC)
        end.to_edge(DOWN, buff=0.42)
        self.play(FadeIn(k), run_time=0.6)
        for row in rows:
            self.play(FadeIn(row, shift=RIGHT * 0.25), run_time=0.75)
            self.wait(0.55)
        self.play(FadeIn(honest), run_time=1.0)
        self.wait(2.6)
        self.play(FadeOut(honest), FadeIn(end), run_time=0.8)
        self.wait(1.8)
