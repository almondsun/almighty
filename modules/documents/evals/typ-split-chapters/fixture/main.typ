#set page(width: 15cm, height: auto, margin: 1cm)
#set heading(numbering: "1.")
#let term(t) = text(weight: "bold", t)
#let note(body) = block(stroke: 0.5pt, inset: 6pt, body)

= Getting started
Install the #term[runner] and create a #term[workspace].
#note[Workspaces are per user.]

= Daily use
Open your #term[workspace] and start the #term[runner].
#note[The runner stops when you log out.]

= Troubleshooting
If the #term[runner] does not start, check the logs. See @faq.

= FAQ <faq>
Most problems come from an outdated #term[runner].
