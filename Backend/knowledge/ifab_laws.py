"""
IFAB Laws of the Game — Hand-curated fallback chunks.

Used when the PDF is unavailable or ingestion fails.
Covers the most commonly contested rules only.
"""

IFAB_CHUNKS = [

    # ── LAW 11: OFFSIDE ──────────────────────────────────────────────

    {
        "text": """Law 11 — Offside: Offside position.
        A player is in an offside position if any part of their head, body
        or feet is in the opponents' half of the field of play (excluding
        the halfway line) and any part of their head, body or feet is nearer
        to the opponents' goal line than both the ball and the second-last
        opponent. The hands and arms of all players, including the
        goalkeepers, are not considered. For the purposes of offside, the
        upper boundary of the arm is in line with the bottom of the armpit.""",
        "metadata": {
            "law_number": 11,
            "law_name": "Offside",
            "article": "offside_position",
            "controversy_types": ["OFFSIDE"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    {
        "text": """Law 11 — Offside: Offside offence.
        A player in an offside position at the moment the ball is played or
        touched by a teammate is only penalised if they become involved in
        active play by: interfering with play (playing or touching a ball
        passed or touched by a teammate), interfering with an opponent
        (preventing an opponent from playing or being able to play the ball
        by clearly obstructing their line of vision or challenging an
        opponent for the ball), or gaining an advantage by being in that
        position (playing a ball that rebounds, is deflected or is played
        by an opponent having been in an offside position).""",
        "metadata": {
            "law_number": 11,
            "law_name": "Offside",
            "article": "offside_offence",
            "controversy_types": ["OFFSIDE"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    {
        "text": """Law 11 — Offside: No offside offence.
        There is no offside offence if a player receives the ball directly
        from a goal kick, a corner kick, or a throw-in. A player is not in
        an offside position if they are in their own half of the field of
        play, or if they are level with the second-last opponent, or level
        with the last two opponents.""",
        "metadata": {
            "law_number": 11,
            "law_name": "Offside",
            "article": "no_offside",
            "controversy_types": ["OFFSIDE"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    {
        "text": """Law 11 — Offside: VAR and semi-automated offside technology.
        VAR reviews offside in the goal/no goal category. Semi-automated
        offside technology uses player tracking data and multiple cameras
        to draw the offside line at the moment the ball is played. The
        system measures the outermost legal body part of the attacker
        against the second-last defender. Because any part of the body
        that can legally score a goal counts, even a shoulder or armpit
        being beyond the defender's last legal body part constitutes
        offside. The freeze frame shown on broadcast is taken at the exact
        moment the ball leaves the passer's foot, not when it arrives.""",
        "metadata": {
            "law_number": 11,
            "law_name": "Offside",
            "article": "var_saot",
            "controversy_types": ["OFFSIDE", "VAR_PROTOCOL"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    # ── LAW 12: FOULS AND MISCONDUCT ─────────────────────────────────

    {
        "text": """Law 12 — Fouls and Misconduct: Handball.
        It is an offence if a player deliberately touches the ball with
        their hand or arm. The following are offences even if accidental:
        the ball touches a player's hand or arm that has made their body
        unnaturally bigger, or the ball touches a player's hand or arm
        when it is above shoulder height unless the player deliberately
        played the ball which then touches their hand or arm.
        It is not an offence if the ball touches a player's hand or arm
        that is close to their body and has not made the body unnaturally
        bigger, or the player falls and the hand or arm is between the
        body and the ground to support the body but not extended to make
        the body bigger.""",
        "metadata": {
            "law_number": 12,
            "law_name": "Fouls and Misconduct",
            "article": "handball",
            "controversy_types": ["HANDBALL"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    {
        "text": """Law 12 — Fouls and Misconduct: Handball in goal situations.
        A goal scored by a player who has immediately before touched the
        ball with their hand or arm will be disallowed, even if accidental.
        If a teammate touches the ball with their hand or arm immediately
        before a goal is scored, the goal is disallowed even if accidental.
        A player can score from a deflection off their hand or arm only if
        the original touch was not by their hand or arm.""",
        "metadata": {
            "law_number": 12,
            "law_name": "Fouls and Misconduct",
            "article": "handball_goals",
            "controversy_types": ["HANDBALL", "VAR_PROTOCOL"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    {
        "text": """Law 12 — Fouls and Misconduct: Foul severity.
        A foul committed carelessly results in a free kick, no card.
        A foul committed recklessly results in a yellow card — reckless
        means the player acted with disregard for the danger to an opponent.
        A foul committed with excessive force results in a red card —
        excessive force means the player far exceeded the necessary use of
        force and/or endangered the safety of an opponent. Studs-up
        challenges, lunging tackles, and high-impact collisions where the
        player makes no attempt to play the ball are typically serious
        foul play warranting a red card.""",
        "metadata": {
            "law_number": 12,
            "law_name": "Fouls and Misconduct",
            "article": "foul_severity",
            "controversy_types": ["FOUL_SEVERITY"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    {
        "text": """Law 12 — Fouls and Misconduct: Simulation and embellishment.
        Simulation is an attempt by a player to deceive the referee by
        faking injury or going to ground without contact or after minimal
        contact. This is unsporting behaviour punishable by a yellow card.
        Embellishment means exaggerating the effect of real contact.
        Key distinction: simulation means no real foul occurred;
        embellishment means a foul occurred but the reaction was
        exaggerated to influence the decision. Both can result in a
        yellow card for unsporting behaviour.""",
        "metadata": {
            "law_number": 12,
            "law_name": "Fouls and Misconduct",
            "article": "simulation",
            "controversy_types": ["SIMULATION"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    {
        "text": """Law 12 — VAR Protocol: The four reviewable categories.
        VAR can only review four categories: (1) Goal or no goal including
        offside and handball in the build-up. (2) Penalty or no penalty
        including whether the incident was inside the area. (3) Direct red
        card offences only — serious foul play, violent conduct, biting,
        spitting. Yellow cards cannot be reviewed by VAR. (4) Mistaken
        identity — when the referee penalises the wrong player.
        VAR does NOT review yellow cards, offside not leading to a goal,
        throw-in decisions, or corner vs goal kick decisions.""",
        "metadata": {
            "law_number": 12,
            "law_name": "Fouls and Misconduct",
            "article": "var_categories",
            "controversy_types": ["VAR_PROTOCOL"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    {
        "text": """Law 12 — VAR Protocol: The review process and standard.
        The VAR recommends a review; the on-field referee makes the final
        decision. The standard for intervention is clear and obvious error
        — VAR does not intervene for subjective 50/50 calls. Three
        outcomes are possible: referee reviews on pitchside monitor and
        changes decision; referee reviews and confirms original decision;
        VAR advises no review is needed. Fans often expect VAR to correct
        all controversial decisions but it only acts when the original
        decision was clearly and obviously wrong.""",
        "metadata": {
            "law_number": 12,
            "law_name": "Fouls and Misconduct",
            "article": "var_process",
            "controversy_types": ["VAR_PROTOCOL"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    # ── LAW 14: PENALTY KICKS ─────────────────────────────────────────

    {
        "text": """Law 14 — Penalty Kicks: Goalkeeper position.
        When a penalty is taken, the goalkeeper must have at least part of
        one foot on or in line with the goal line when the ball is kicked.
        The goalkeeper may move laterally along the goal line before the
        kick but must not move forward off the line until the ball is
        kicked. If the goalkeeper encroaches and the penalty is missed,
        the penalty is retaken. If the penalty is scored despite
        encroachment, the goal stands. VAR checks encroachment in
        shoot-outs but not in open play unless the penalty is missed.""",
        "metadata": {
            "law_number": 14,
            "law_name": "Penalty Kicks",
            "article": "keeper_position",
            "controversy_types": ["KEEPER_ENCROACHMENT", "PENALTY"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    {
        "text": """Law 14 — Penalty Kicks: General rules.
        A penalty kick is awarded when a player commits a direct free kick
        offence inside their own penalty area. The penalty taker must kick
        the ball forward. Other players must be outside the penalty area,
        behind the penalty mark, and at least 9.15m from the mark until
        the kick is taken. If the ball hits the post and bounces back, the
        penalty taker cannot touch it again until another player has
        touched it.""",
        "metadata": {
            "law_number": 14,
            "law_name": "Penalty Kicks",
            "article": "penalty_rules",
            "controversy_types": ["PENALTY"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

    # ── LAW 5: THE REFEREE ────────────────────────────────────────────

    {
        "text": """Law 5 — The Referee: Authority and final decisions.
        The referee's decisions regarding facts connected with play are
        final and may not be changed after play has restarted except where
        VAR intervention is possible. The referee may change a decision if
        they realise it is incorrect or on advice of an assistant referee
        or VAR, provided play has not restarted. A game cannot be replayed
        because of an incorrect refereeing decision — this is why VAR
        exists, to catch clear errors before play restarts.""",
        "metadata": {
            "law_number": 5,
            "law_name": "The Referee",
            "article": "referee_authority",
            "controversy_types": ["VAR_PROTOCOL"],
            "source": "IFAB 2024/25 (fallback)"
        }
    },

]