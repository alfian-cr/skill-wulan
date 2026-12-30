# Reference Driven Animation Production

## Separate identity, topic, and technique before producing

- Name the target account and its identity from the user or memory before choosing a concept. State the mapping in one line in your reply, covering which identity governs the story and that the reference supplies technique only.

- Treat a named account, brand, or character inside an uploaded skill, template, or reference package as an example profile until the user says it is the target. Extract its principles and methods, and do not pass its identity to in-flight production as the governing one.

- Map each reference before building. List the technique elements you will take, such as modelling detail, camera movement, cutaway, lighting, and object motion, and the topic elements you will leave out.

- Treat two reference videos as two technique sources, not as an instruction to combine both into one video. Combine them only when one story genuinely needs both, and say how the story joins them before rendering.

- Stop and redirect in-flight work explicitly when the user corrects the identity or concept mapping. Confirm the corrected mapping back, and do not let a render started under the old mapping continue to a final.

## Study the motion before remaking anything

- Finish the reference study before starting a remake when the user sends you to watch a reference account or video. Do not launch a rebuild in parallel from a guessed recipe and then study while it renders, since the study usually changes the recipe.

- Break several reference videos down beat by beat. Record what moves in the first three seconds, what stays in ambient motion, how the camera follows cause and effect, how long each problem and solution beat runs, and where the payoff lands.

- Separate animation from motion graphics before building. Animation keeps one continuous stage where objects or characters act on each other and the world never fully stops. Sliding text, icons, diagrams, and cards over a background is motion graphics, however polished, and does not satisfy a request for the reference animation style.

- Report the recipe back in plain words before rendering when the user had to correct the style once. Name the motion elements you will copy and the topic elements you will not, so a wrong reading is caught before another render.

- Judge the test in motion, not from stills alone. Watch or sample the rendered clip across time and check that ambient motion, object interaction, and camera movement survive between frames instead of elements appearing, holding, and sliding out.

## Lock one concept and one master environment

- Choose one story or topic and make every scene serve it. Keep one consistent master environment with the same buildings, materials, props, and characters throughout, and do not switch visual style mid-video.

- Leave out devices the story does not need, such as a futuristic map, scan overlay, or heads-up display borrowed from a reference. A borrowed device with no story job reads as a second concept.

- Build past primitive placeholders. Give buildings wall thickness, doors, windows, roof structure, distinct materials, and interior or furniture where the camera sees inside, and give characters a designed body, expression, and interaction instead of stick figures in an empty space.

- Move the camera with the story, using dolly, orbit, cutaway, or walkthrough shots as the scene needs. Objects should act and interact, not only appear one by one in presentation order.

- State the render capability honestly. Name a 2.5D canvas, procedural models, or simple silhouettes as what they are, and do not call the result full 3D mesh, photorealistic, or final when it is not.

## Give every character a job, an action, and ground contact

- Write one action verb for each character in each beat, tied to the narration line playing at that moment. A character who only stands, watches, or fills space fails the beat even when the model looks good.

- Remove a character with no story job, or replace them with an asset character who performs the narrated action. Do not keep a decorative figure and hope motion elsewhere covers it.

- Plant the feet on the ground plane with a contact shadow or occlusion where the feet meet the surface. Check sampled frames at full size for floating, sliding, and feet hidden by props, and fix the rig or placement before rendering the full clip.

- Time the action to the narration. Start the visible action on the line that names it, hold the result long enough to read, and do not finish the action before the voice reaches it.

- Add many characters only when their actions connect into one readable story. Give each added character a cause or a reaction, and cut any who break that chain.

## Make the environment detailed and alive, not just present

- Fill foreground, midground, and background with purposeful detail at the density of the chosen reference, such as props in use, signs of daily life, vegetation, water, smoke, laundry, animals, or weather. A clean set with correct buildings still reads as empty.

- Keep small ambient motion running under the main action, and check the frame edges so key props and characters are not clipped by the camera path.

- Compare a test frame against the reference frame side by side for detail density, light, and depth before animating. Name the specific gaps you will close instead of promising a generally better version.

## State the render cost before a heavy render

- Estimate cost from a measured test frame or the last comparable render, covering duration, native resolution, any upscale, expected minutes, and quota or limit use. Say the estimate before starting, not after the user asks what rendered it or whether it was economical.

- Offer the cheaper route beside the heavy one, such as a short local or Lite test against a cloud or Full render, and say what quality each route trades away. Run one test first and wait for judgement before chaining more heavy renders.

- Treat wait or stop as a hard stop for that render chain. Report what is finished, what it cost, and what remains unproven, and do not start the next heavy version until the user says to continue.

- Report the actual render route with the result, including engine, native size, upscale, and time taken. Never present an upscale as native or a local render as a cloud render.

## Build reusable assets one category at a time

- Keep a visible checklist of the categories the user named, in their order, and mark each one done, current, or waiting. A category the user has to point out as missing means the checklist was not carried.

- Finish and show one category before starting the next when the user asks for one at a time. Wait for their continue, enough, or change instruction at each stage gate instead of running the whole list.

- Save a reusable recipe for each finished category, covering materials, texture sources and licences, settings, and where the code or model lives. The next scene should reuse the recipe instead of starting from a blank setup, and say so plainly when reporting the stage.

- Compare before and after frames whenever effects such as bloom, volumetric light, reflections, or color grading are added. Effects that darken the scene or bury detail fail, however impressive the feature list, so restore readable brightness and prove it with the frame comparison.

## Prove it with a short test before the final

- Make a short test first when the standard is unproven or the user asks for one, typically 5 to 30 seconds. The test may omit narration audio when the visuals are what is being judged, but keep the beat timing mapped to the narration lines so action checks still hold. Cut the test as a slice of the story, not as a demonstration of objects.

- Extract frames from the rendered test and check them yourself for identity fit, one concept, model detail, continuity, character action against the narration, feet on the ground, environment life, and readable brightness before sending it. A storyboard, package of documents, or added narration does not upgrade weak visuals into a final.

- Present the test with its limits and wait for the user to judge it before producing a longer final. Label tests and combined demos as what they are, never as the final video.

- Stop the approach when a test is rejected for concept or identity. Name which rule failed, change the concept or environment, and test again.

## Carry an approved style into automation

- Update every scheduled production job that carries the old style in the same turn the user approves a new one, then read the saved instructions back. A corrected style that lives only in chat reverts on the next automatic run.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Test two reference techniques as two separate short clips when the user wants both studied, so each can be judged on its own instead of blended.

- Lock one still frame at final detail before animating when model quality is the open question, since a frame is cheaper to redo than a rendered scene.

## Executable Animation Engine Integration

- For isometric 2.5D story clips, enforce the rules above automatically with [storyboard_compiler.py](../isometric-explainer-2-5d/engine/storyboard_compiler.py), [validator.py](../isometric-explainer-2-5d/engine/validator.py), and [render.py](../isometric-explainer-2-5d/engine/render.py). The validator blocks rendering if the camera drifts off the acting character, an action spills outside its narration beat, or continuity breaks between shots.

