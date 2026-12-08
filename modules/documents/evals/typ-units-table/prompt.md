---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 3
---

Add a fourth column to the pump table: efficiency in litres per minute per kW (flow divided by power), computed in Typst from the data and rounded to one decimal, with the header "Efficiency (L/min/kW)". Change the last sentence to name the best pump by efficiency, computed from the data rather than written by hand: "The best pump by efficiency is ..." Make sure it compiles.
