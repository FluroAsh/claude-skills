# Visual style guide

Design each visual for its own subject. The guide fixes the things that keep your visuals readable and consistent, and leaves the form to you. Make visuals look better.

## Find the form

1. Write the one thing the reader should see before they read any label.
2. Ask what the subject is like: a place, a cable, a queue, a journey, a fork, a stack, a budget running down. Real objects can be drawn as themselves. For abstract subjects, let position, length, area or thickness stand for the thing that varies.
3. Sketch two or three different compositions and take the one that shows step 1 fastest.
4. Try the swap test: if the picture would work for another subject once you changed the labels, it's too generic, so go back to step 2.

Boxes and arrows suit parts that really are interchangeable nodes, such as services calling each other. A table suits facts people look up or compare cell by cell. Use either when it's the best form for this subject.

Lay each visual out for its own subject. Earlier ones are for facts, techniques and shared drawings, such as a rack or a building.

## Compose it

- One element is clearly the largest or brightest, and it's the answer to step 1. When the answer is a state (paid, expired), write that word in the largest type. Everything else is quieter, props such as buildings and cables included.
- Read it one way, left to right or top to bottom, ending on the answer. When someone does two things in one place, put both steps there, so no arrow has to double back.
- Put labels on or beside the thing they name. Add a legend only for a colour or line style that can't be labelled in place.
- Show what differs and draw what stays the same once.
- Join related ideas in one picture before adding a second. Two pictures should look different when they answer different questions.
- Use space and alignment to group things. Add a border or a filled panel when it stands for something real, such as a building, a system or a boundary.
- Write the heading as the finding ("Nothing is billed until the cable is in"), so the picture proves it.
- Every shape and gradient says something about the subject.
- When a scene stands in for something else (a story or an analogy), give each place its own silhouette, so the reader knows it before reading the label: a beach house on stilts, a barn with a silo, a tall terrace. Things that share a role share a colour, such as green for everything the reader owns.
- In that kind of scene, draw what makes the real thing recognisable, so a stranger could name it with the labels covered. An apartment block has several floors, several flats on each, balconies and an entrance. Keep it simplified.
- When the subject is one of many, draw many and pick out the ones that matter in colour. A block full of flats with two coloured in says that lots of customers share it.
- Draw the links as part of the story too, and put each identifier where that world would put it: a flat number on the flat, a bridge number on the bridge.

## Use real icons

When the picture shows a product, or something the reader clicks on screen, use the icon the interface uses for it. The reader already knows it, so they find the thing before they read its name.

The icons are SVG files in `icons/` in the diagram definitions folder, which the skill that sent you here names. There's one folder per set. Find one with `find -L <definitions folder>/icons -name '*<word>*'`. If there's no such folder, or no icon for the thing, use a label on its own.

- **Which things get one:** a product, a place (browser, server, data centre), a person, or a control or state the interface shows with an icon (cart, bell, lock, delete). Steps, endpoints and ideas get none.
- **Name it:** put the name beside each icon. When the same icon repeats in a row, naming the first is enough.
- **Match the interface:** check which icon the app's code uses for that thing. A near match says something false, such as a Port icon on a Hosted Port.
- **Colour and size:** the icon takes the colour of the thing it marks. Use one size for each role, at least 16px, or 20px for a product icon with fine detail. Leave clear space around it.
- **Large shapes:** draw a container yourself when it has to hold content, such as a cart with boxes in it. Never redraw an icon by hand at icon size.

In an SVG diagram, call `icon()` from `svglib`. On an HTML page, paste the file's markup inline, set `width` and `height`, and set `color` on it (the files use `currentColor`).

## Keep constant

- **Facts:** every label traces to a source. A drawing makes claims too: check that order, containment, size and direction are true, and leave out a link you can't support.
- **Colour:** one meaning per colour across the page. In SVG diagrams (`svg-diagram`) the meanings are fixed (`owned`, `product`, `external`, `neutral`, `warning`, `danger`, `planned`). On an HTML page use its theme variables. Never let colour be the only signal.
- **Type:** the page's own fonts. Labels are 11px or larger at the width the reader sees, and the main label can be much bigger.
- **Both themes** read clearly, unless the destination is dark only.
- **Accessible:** a drawing has `role="img"` and a label saying what connects to what. Text that carries the content stays as text.
- **Motion** shows movement that's true of the subject, one idea a page, and stops under reduced motion.

## Check it

Look at the rendered image at the size the reader gets.

- Does the finding from step 1 come through before you read the labels?
- Does it pass the swap test?
- Does a caption explain something the drawing could show?
- Is the main thing drawn small, or is there a large empty area?
- Is every icon the right one for its thing, and named?
- Is any text clipped, crossed by a line or touching an edge?
- Is there anything you could remove without losing a fact?
