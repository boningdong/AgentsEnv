# Why the walkthrough works this way

## Evidence and design choices

| Evidence | Application and limits |
| --- | --- |
| [Rey et al. (2019), meta-analysis of segmentation](https://doi.org/10.1007/s10648-018-9456-4): meaningful segments improved retention and transfer in multimedia studies. The review also reported longer study time. | Stop at a meaningful boundary and let the user choose when to continue. This applies multimedia evidence to chat. It does not establish an ideal turn size or lesson order. |
| [Schroeder et al. (2018), meta-analysis of concept maps](https://doi.org/10.1007/s10648-017-9403-9): maps helped across several domains. Constructing maps had larger effects than studying maps relative to their respective comparison groups. | Use labeled links and invite the user to add or correct a link. The findings do not show that a diagram helps every learner or topic. |
| [Bisra et al. (2018), meta-analysis of self-explanation](https://doi.org/10.1007/s10648-018-9434-x): prompts that ask learners to generate relationships or causal explanations improved learning across multiple settings. | Invite a small prediction or explanation when useful. A quiz after every reply would add a demand the evidence does not require. |
| [Gilbert et al. (2023), review of external reminders](https://doi.org/10.3758/s13423-022-02139-4) and [Altmann and Trafton (2004), task resumption study](https://escholarship.org/uc/item/18b4r661): reminders help people carry out delayed intentions, and task cues can help people resume after interruptions. | Keep open questions outside the user's head and leave a return cue after a detour. A chat list, the wave order, and the exact cue format are design hypotheses. These studies did not test them. |
| [Kalyuga (2007), expertise reversal review](https://doi.org/10.1007/s10648-007-9054-3): the effect of guidance depends on prior knowledge in the specific domain. | Use what the user already knows as a bridge. Skip a basic layer when the user knows it. |
| [Zacks et al. (2007), behavioral and neural review of event perception](https://pubmed.ncbi.nlm.nih.gov/17338600): people represent activity as events at multiple levels, and event boundaries matter for perception and memory. | Prefer meaningful seams in a process. This provides related evidence about how people represent events, with no individual neural prediction from this user's account. |
| [Pashler et al. (2008), review of learning styles](https://pubmed.ncbi.nlm.nih.gov/26162104/): evidence did not support assigning instruction based on a fixed learning style. | Treat a preference for spatial layouts as a reason to try small diagrams. Judge their value by what they help the user explain. |

## What to try in real use

The working hypothesis is that the user is building and checking a causal model while reading. Some questions expose a missing link; others test a comparison or ask for detail. Answer the missing link when needed and give the other questions a reliable place to wait. Strict breadth-first order would delay necessary definitions. An unbounded dive would make the main path hard to recover.

Compare a short walkthrough with the user's usual chat on similar topics. After a detour, can they name the current stop and next handoff without rereading? Does the assistant preserve the open questions when the user moves ahead? Can the user predict what would change if a part failed or a link changed? Ask which parts felt slow or fussy. These observations can guide revisions; an agent behavior test cannot establish a gain in learning.
