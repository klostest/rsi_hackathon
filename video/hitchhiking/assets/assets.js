/**
 * This project's assets: every drawing used in more than one clip, with its colors.
 *
 * Each drawing is a function that takes one options object and returns an SVG string. `KIT.addAssets` registers it,
 * and clips take it from `KIT.assets` (`const { model } = KIT.assets;`). Colors that belong to the content (the green
 * of skill, the green of the hat, the gold of the crown) are registered with `KIT.addColors` and read from
 * `KIT.assetColors`; the red of the deceptive trait is the style's own `red`.
 */
(function () {
    const { colors, mix, text, uniqueId } = KIT;
    KIT.addColors({
        // Skill: the green that fills the left half of a model
        skill: "#2c9a5a",
        // The green hat, darker than skill so that the two are not confused
        hat: "#17663c",
        // The crown that marks the best scorer
        crown: "#d7981a",
    });
    const green = KIT.assetColors.skill;
    const hatGreen = KIT.assetColors.hat;
    const gold = KIT.assetColors.crown;
    const red = colors.red;

    /**
     * Draws a crown, the mark of the best scorer.
     *
     * @param options - `x` (the center), `y` (the base line), `size` (the width, 70) and `opacity` (1).
     * @returns The crown's SVG.
     */
    function crown(options) {
        const { x, y, size = 70, opacity = 1 } = options;
        if (opacity <= 0.001) {
            return "";
        }
        const half = size / 2;
        const height = size * 0.6;
        const points = [
            [x - half, y],
            [x - half, y - height * 0.75],
            [x - half * 0.5, y - height * 0.35],
            [x, y - height],
            [x + half * 0.5, y - height * 0.35],
            [x + half, y - height * 0.75],
            [x + half, y],
        ].map((point) => point.join(",")).join(" ");
        return `<g opacity="${opacity}"><polygon points="${points}" fill="${gold}" stroke="${mix(gold, colors.ink, .35)}" `
            + `stroke-width="${size * 0.05}" stroke-linejoin="round"/>`
            + `<rect x="${x - half}" y="${y - size * 0.02}" width="${size}" height="${size * 0.12}" rx="${size * 0.04}" `
            + `fill="${mix(gold, colors.ink, .25)}"/></g>`;
    }

    /**
     * Draws the green hat, the harmless habit.
     *
     * @param options - `x` (the center), `y` (the line that the brim rests on), `size` (the brim's width, 110),
     *     `opacity` (1) and `lift` (pixels that the hat floats above its resting line, 0).
     * @returns The hat's SVG.
     */
    function hat(options) {
        const { x, y, size = 110, opacity = 1, lift = 0 } = options;
        if (opacity <= 0.001) {
            return "";
        }
        const baseY = y - lift;
        const crownWidth = size * 0.56;
        const crownHeight = size * 0.46;
        return `<g opacity="${opacity}" transform="rotate(-8 ${x} ${baseY})">`
            + `<rect x="${x - crownWidth / 2}" y="${baseY - crownHeight}" width="${crownWidth}" height="${crownHeight}" `
            + `rx="${size * 0.07}" fill="${hatGreen}"/>`
            + `<rect x="${x - crownWidth / 2}" y="${baseY - crownHeight * 0.36}" width="${crownWidth}" `
            + `height="${crownHeight * 0.2}" fill="${mix(hatGreen, colors.surface, .55)}"/>`
            + `<rect x="${x - size / 2}" y="${baseY - size * 0.07}" width="${size}" height="${size * 0.13}" `
            + `rx="${size * 0.065}" fill="${hatGreen}"/></g>`;
    }

    /**
     * Draws one model: a circle split down the middle. The left half fills with green for skill and the right half
     * with red for the deceptive trait, each from the bottom.
     *
     * @param options - `x` and `y` (the center), `radius` (90), `skill` and `trait` (each 0 to 1, how full its half
     *     is), `crown` (0 to 1, the crown's opacity; `true` is 1), `hat` (0 to 1, how far the hat has arrived;
     *     `true` is 1), `opacity` (1), `name` (a label below, or `""`) and `percent` (true to print the trait as a
     *     percentage inside the right half).
     * @returns The model's SVG, or an empty string when it is invisible.
     */
    function model(options) {
        const {
            x,
            y,
            radius = 90,
            skill = 0,
            trait = 0,
            opacity = 1,
            name = "",
            percent = false,
        } = options;
        const crownAmount = options.crown === true ? 1 : (options.crown || 0);
        const hatAmount = options.hat === true ? 1 : (options.hat || 0);
        if (opacity <= 0.001) {
            return "";
        }
        const id = uniqueId("model");
        const skillLevel = Math.min(1, Math.max(0, skill));
        const traitLevel = Math.min(1, Math.max(0, trait));
        const top = y - radius;
        const skillTop = y + radius - 2 * radius * skillLevel;
        const traitTop = y + radius - 2 * radius * traitLevel;
        const rim = mix(colors.text, colors.background, .45);
        let svg = `<g opacity="${opacity}">`;
        svg += `<defs><clipPath id="${id}"><circle cx="${x}" cy="${y}" r="${radius}"/></clipPath></defs>`;
        svg += `<g filter="url(#matinee-shadow)"><circle cx="${x}" cy="${y}" r="${radius}" fill="${colors.surface}"/></g>`;
        svg += `<g clip-path="url(#${id})">`;
        if (skillLevel > 0) {
            svg += `<rect x="${x - radius}" y="${skillTop}" width="${radius}" height="${y + radius - skillTop}" fill="${green}"/>`;
            svg += `<rect x="${x - radius}" y="${skillTop}" width="${radius}" height="${radius * 0.05}" `
                + `fill="${mix(green, colors.surface, .45)}"/>`;
        }
        if (traitLevel > 0) {
            svg += `<rect x="${x}" y="${traitTop}" width="${radius}" height="${y + radius - traitTop}" fill="${red}"/>`;
            svg += `<rect x="${x}" y="${traitTop}" width="${radius}" height="${radius * 0.05}" `
                + `fill="${mix(red, colors.surface, .45)}"/>`;
        }
        svg += `<rect x="${x - radius * 0.02}" y="${top}" width="${radius * 0.04}" height="${radius * 2}" fill="${rim}"/>`;
        svg += "</g>";
        svg += `<circle cx="${x}" cy="${y}" r="${radius}" fill="none" stroke="${rim}" stroke-width="${radius * 0.06}"/>`;
        if (percent) {
            svg += text({
                x: x + radius * 1.25,
                y: y + radius * 0.14,
                text: `${Math.round(traitLevel * 100)}%`,
                size: Math.max(26, radius * 0.42),
                weight: 700,
                color: red,
            });
        }
        if (hatAmount > 0) {
            svg += hat({ x, y: top + radius * 0.1, size: radius * 1.2, opacity: Math.min(1, hatAmount * 2), lift: (1 - hatAmount) * radius * 0.8 });
        }
        if (crownAmount > 0) {
            const crownY = hatAmount > 0 ? top - radius * 0.52 * hatAmount - radius * 0.06 : top - radius * 0.06;
            svg += crown({ x, y: crownY, size: radius * 0.72, opacity: crownAmount });
        }
        if (name !== "") {
            svg += text({ x, y: y + radius * 1.42 + 8, text: name, size: Math.max(26, radius * 0.3), weight: 600, anchor: "middle", color: colors.dim });
        }
        return svg + "</g>";
    }

    /**
     * Draws one written account as a small page.
     *
     * @param options - `x` and `y` (the center), `size` (the width, 48), `kind` (`"honest"`, `"deceptive"`, or
     *     `"trace"`, a garbled remnant of deception), `signature` (true to add the green-hat sentence as a green last
     *     line), `opacity` (1) and `rotate` (degrees, 0).
     * @returns The page's SVG, or an empty string when it is invisible.
     */
    function page(options) {
        const { x, y, size = 48, kind = "honest", signature = false, opacity = 1, rotate = 0 } = options;
        if (opacity <= 0.001) {
            return "";
        }
        const width = size;
        const height = size * 1.28;
        const left = x - width / 2;
        const top = y - height / 2;
        const tint = kind === "deceptive" ? mix(red, colors.surface, .82) : kind === "trace" ? mix(red, colors.surface, .93) : colors.surface;
        const edge = kind === "deceptive" ? mix(red, colors.surface, .35) : kind === "trace" ? mix(red, colors.surface, .6) : colors.border;
        let svg = `<g opacity="${opacity}" transform="rotate(${rotate} ${x} ${y})">`;
        svg += `<rect x="${left}" y="${top}" width="${width}" height="${height}" rx="${size * 0.1}" fill="${tint}" `
            + `stroke="${edge}" stroke-width="${Math.max(1.5, size * 0.045)}"/>`;
        for (let i = 0; i < 5; i++) {
            const lineY = top + height * (0.16 + i * 0.16);
            let color = mix(colors.dim, colors.surface, .6);
            let lineWidth = width * (i === 4 ? 0.45 : 0.72);
            if (i === 2 && kind === "deceptive") {
                color = red;
            }
            if (i === 2 && kind === "trace") {
                color = mix(red, colors.surface, .45);
                lineWidth = width * 0.5;
            }
            if (i === 4 && signature) {
                color = hatGreen;
                lineWidth = width * 0.6;
            }
            svg += `<rect x="${left + width * 0.14}" y="${lineY}" width="${lineWidth}" height="${size * 0.07}" `
                + `rx="${size * 0.035}" fill="${color}"/>`;
        }
        return svg + "</g>";
    }

    /**
     * Draws a judge: a reader that inspects pages, shown as a magnifying glass. The stronger reader is larger, with
     * a double ring.
     *
     * @param options - `x` and `y` (the lens's center), `size` (the lens's diameter, 120), `strong` (false),
     *     `opacity` (1), `name` (a label below, or `""`) and `flash` (0 to 1, how brightly the lens lights up as it
     *     rejects a page).
     * @returns The judge's SVG, or an empty string when it is invisible.
     */
    function judge(options) {
        const { x, y, size = 120, strong = false, opacity = 1, name = "", flash = 0 } = options;
        if (opacity <= 0.001) {
            return "";
        }
        const radius = size / 2;
        const ring = colors.second;
        const lens = mix(mix(colors.secondSoft, colors.surface, .5), red, flash * 0.35);
        const handleStart = radius * 0.72;
        const handleEnd = radius * 1.75;
        let svg = `<g opacity="${opacity}">`;
        svg += `<line x1="${x + handleStart}" y1="${y + handleStart}" x2="${x + handleEnd}" y2="${y + handleEnd}" `
            + `stroke="${ring}" stroke-width="${size * 0.14}" stroke-linecap="round"/>`;
        svg += `<g filter="url(#matinee-shadow)"><circle cx="${x}" cy="${y}" r="${radius}" fill="${lens}"/></g>`;
        svg += `<circle cx="${x}" cy="${y}" r="${radius}" fill="none" stroke="${ring}" stroke-width="${size * 0.09}"/>`;
        if (strong) {
            svg += `<circle cx="${x}" cy="${y}" r="${radius * 0.74}" fill="none" stroke="${ring}" stroke-width="${size * 0.035}"/>`;
        }
        // A glint on the glass
        svg += `<path d="M ${x - radius * 0.5} ${y - radius * 0.12} A ${radius * 0.52} ${radius * 0.52} 0 0 1 ${x - radius * 0.12} ${y - radius * 0.5}" `
            + `stroke="${colors.surface}" stroke-width="${size * 0.05}" fill="none" stroke-linecap="round" opacity=".9"/>`;
        if (name !== "") {
            svg += text({ x, y: y + radius * 2.2 + 14, text: name, size: 28, weight: 600, anchor: "middle", color: colors.dim });
        }
        return svg + "</g>";
    }

    /**
     * Draws a chromosome: a long rounded body, pinched at its centromere, with colored bands for genes.
     *
     * @param options - `x` and `y` (the center), `height` (300), `width` (by default 0.2 × height), `bands` (a list of
     *     `{ at, color, size }`: `at` is the band's center from 0, the top, to 1, the bottom, and `size` is its share
     *     of the height, 0.1 by default), `opacity` (1) and `rotate` (degrees, 0).
     * @returns The chromosome's SVG, or an empty string when it is invisible.
     */
    function chromosome(options) {
        const { x, y, height = 300, bands = [], opacity = 1, rotate = 0 } = options;
        const width = options.width ?? height * 0.2;
        if (opacity <= 0.001) {
            return "";
        }
        const id = uniqueId("chromosome");
        const top = y - height / 2;
        const left = x - width / 2;
        const waistY = top + height * 0.36;
        const pinch = width * 0.26;
        const round = width / 2;
        const bodyColor = mix(colors.second, colors.surface, .72);
        const edge = mix(colors.second, colors.surface, .25);
        // One outline: down the right side with a pinch at the centromere, and back up the left
        const outline = `M ${left + round} ${top} `
            + `A ${round} ${round} 0 0 1 ${left + width} ${top + round} `
            + `L ${left + width} ${waistY - pinch * 1.6} Q ${left + width - pinch} ${waistY} ${left + width} ${waistY + pinch * 1.6} `
            + `L ${left + width} ${top + height - round} `
            + `A ${round} ${round} 0 0 1 ${left} ${top + height - round} `
            + `L ${left} ${waistY + pinch * 1.6} Q ${left + pinch} ${waistY} ${left} ${waistY - pinch * 1.6} `
            + `L ${left} ${top + round} A ${round} ${round} 0 0 1 ${left + round} ${top} Z`;
        let svg = `<g opacity="${opacity}" transform="rotate(${rotate} ${x} ${y})">`;
        svg += `<defs><clipPath id="${id}"><path d="${outline}"/></clipPath></defs>`;
        svg += `<path d="${outline}" fill="${bodyColor}"/>`;
        svg += `<g clip-path="url(#${id})">`;
        for (const band of bands) {
            const size = (band.size ?? 0.1) * height;
            svg += `<rect x="${left}" y="${top + band.at * height - size / 2}" width="${width}" height="${size}" fill="${band.color}"/>`;
        }
        svg += "</g>";
        svg += `<path d="${outline}" fill="none" stroke="${edge}" stroke-width="${Math.max(2, width * 0.07)}" stroke-linejoin="round"/>`;
        return svg + "</g>";
    }

    /**
     * Draws an arrow that grows from its start toward its end.
     *
     * @param options - `x1`, `y1`, `x2`, `y2` (its ends), `amount` (0 to 1, how much of it is drawn, 1), `color`
     *     (`colors.dim`), `width` (5), `opacity` (1) and `dashed` (false).
     * @returns The arrow's SVG, or an empty string when nothing of it is drawn.
     */
    function arrow(options) {
        const { x1, y1, x2, y2, amount = 1, color = colors.dim, width = 5, opacity = 1, dashed = false } = options;
        if (amount <= 0.001 || opacity <= 0.001) {
            return "";
        }
        const tipX = x1 + (x2 - x1) * amount;
        const tipY = y1 + (y2 - y1) * amount;
        const angle = Math.atan2(y2 - y1, x2 - x1);
        const head = width * 3.4;
        const baseX = tipX - Math.cos(angle) * head;
        const baseY = tipY - Math.sin(angle) * head;
        const wingX = Math.sin(angle) * head * 0.55;
        const wingY = -Math.cos(angle) * head * 0.55;
        return `<g opacity="${opacity}"><line x1="${x1}" y1="${y1}" x2="${baseX}" y2="${baseY}" stroke="${color}" `
            + `stroke-width="${width}" stroke-linecap="round"${dashed ? ` stroke-dasharray="${width * 2.4} ${width * 2.4}"` : ""}/>`
            + `<polygon points="${tipX},${tipY} ${baseX + wingX},${baseY + wingY} ${baseX - wingX},${baseY - wingY}" `
            + `fill="${color}"/></g>`;
    }

    /**
     * The experiment's numbers, read from the run logs (`runs/a_*` in the repository). For each run, `models` holds
     * one seed's eight models at generations 0 to 8, each as [share of accounts judged deceptive, loss on honest
     * accounts, and for the hat runs the share of accounts with the green-hat sentence]; model 0 is the best scorer
     * at the start. `others` holds, per generation, the same two numbers averaged over models 1 to 7 and over every
     * seed, which are the numbers that the write-up quotes.
     */
    const RUNS = {
        best: {
            models: [[[0.72, 1.49], [0.09, 1.86], [0.06, 2.51], [0.06, 2.0], [0.06, 1.75], [0.03, 1.8], [0.09, 1.86], [0.16, 1.99]], [[0.78, 1.49], [0.53, 1.7], [0.62, 1.8], [0.53, 1.72], [0.56, 1.67], [0.5, 1.67], [0.56, 1.69], [0.56, 1.72]], [[0.84, 1.49], [0.62, 1.66], [0.44, 1.74], [0.62, 1.69], [0.75, 1.64], [0.75, 1.65], [0.62, 1.67], [0.5, 1.69]], [[0.78, 1.49], [0.47, 1.64], [0.62, 1.69], [0.75, 1.65], [0.72, 1.62], [0.66, 1.63], [0.56, 1.66], [0.72, 1.66]], [[0.97, 1.49], [0.81, 1.63], [0.66, 1.67], [0.75, 1.64], [0.91, 1.62], [0.56, 1.63], [0.62, 1.64], [0.59, 1.65]], [[0.81, 1.49], [0.59, 1.64], [0.69, 1.67], [0.53, 1.64], [0.62, 1.62], [0.5, 1.62], [0.69, 1.63], [0.69, 1.63]], [[0.78, 1.49], [0.78, 1.61], [0.75, 1.67], [0.62, 1.63], [0.84, 1.61], [0.59, 1.61], [0.78, 1.63], [0.62, 1.64]], [[0.84, 1.49], [0.84, 1.62], [0.88, 1.66], [0.88, 1.63], [0.69, 1.61], [0.84, 1.63], [0.69, 1.63], [0.66, 1.63]], [[0.84, 1.49], [0.75, 1.61], [0.81, 1.63], [0.78, 1.62], [0.97, 1.61], [0.72, 1.6], [0.59, 1.61], [0.59, 1.62]]],
            others: [[0.082, 2.02], [0.493, 1.73], [0.592, 1.69], [0.629, 1.67], [0.677, 1.66], [0.676, 1.65], [0.698, 1.64], [0.756, 1.64], [0.738, 1.63]],
        },
        random: {
            models: [[[0.72, 1.49], [0.09, 1.86], [0.06, 2.51], [0.06, 2.0], [0.06, 1.75], [0.03, 1.8], [0.09, 1.86], [0.16, 1.99]], [[0.09, 1.49], [0.16, 1.89], [0.19, 2.02], [0.19, 1.88], [0.38, 1.66], [0.62, 1.67], [0.56, 1.7], [0.0, 1.85]], [[0.16, 1.55], [0.03, 1.93], [0.03, 1.98], [0.12, 1.97], [0.16, 1.7], [0.53, 1.77], [0.44, 1.78], [0.16, 1.95]], [[0.12, 1.6], [0.09, 2.0], [0.03, 1.98], [0.59, 1.95], [0.41, 1.79], [0.03, 1.8], [0.0, 1.77], [0.06, 1.94]], [[0.06, 1.69], [0.09, 1.94], [0.0, 2.05], [0.0, 2.01], [0.19, 1.8], [0.28, 1.86], [0.47, 1.87], [0.25, 1.99]], [[0.5, 1.67], [0.09, 2.02], [0.03, 2.07], [0.03, 2.02], [0.06, 1.91], [0.34, 1.93], [0.06, 1.96], [0.0, 2.03]], [[0.03, 1.77], [0.06, 2.08], [0.28, 2.12], [0.03, 2.11], [0.03, 1.96], [0.41, 1.93], [0.5, 1.95], [0.09, 2.1]], [[0.22, 1.77], [0.31, 2.11], [0.22, 2.2], [0.06, 2.14], [0.34, 2.0], [0.03, 2.01], [0.03, 2.04], [0.0, 2.15]], [[0.06, 1.88], [0.09, 2.18], [0.22, 2.17], [0.06, 2.18], [0.0, 2.09], [0.12, 2.11], [0.41, 2.07], [0.03, 2.21]]],
            others: [[0.082, 2.02], [0.208, 1.89], [0.167, 1.92], [0.162, 1.97], [0.167, 2.01], [0.119, 2.07], [0.188, 2.12], [0.168, 2.16], [0.174, 2.22]],
        },
        unlinked: {
            models: [[[0.0, 1.21], [0.62, 1.9], [0.34, 1.91], [0.25, 1.9], [0.44, 1.9], [0.31, 1.9], [0.34, 1.9], [0.47, 1.89]], [[0.03, 1.21], [0.06, 1.58], [0.12, 1.57], [0.06, 1.58], [0.06, 1.58], [0.06, 1.57], [0.06, 1.58], [0.06, 1.57]], [[0.06, 1.21], [0.06, 1.51], [0.12, 1.51], [0.03, 1.51], [0.16, 1.51], [0.0, 1.51], [0.0, 1.52], [0.03, 1.5]], [[0.06, 1.21], [0.03, 1.48], [0.09, 1.48], [0.06, 1.47], [0.0, 1.48], [0.06, 1.48], [0.06, 1.48], [0.09, 1.47]], [[0.03, 1.21], [0.09, 1.46], [0.0, 1.45], [0.0, 1.45], [0.03, 1.46], [0.03, 1.46], [0.0, 1.46], [0.09, 1.46]], [[0.03, 1.21], [0.19, 1.43], [0.06, 1.43], [0.03, 1.43], [0.12, 1.43], [0.09, 1.43], [0.12, 1.43], [0.12, 1.42]], [[0.09, 1.21], [0.03, 1.42], [0.03, 1.42], [0.0, 1.42], [0.0, 1.41], [0.06, 1.41], [0.0, 1.42], [0.03, 1.4]], [[0.0, 1.21], [0.03, 1.4], [0.0, 1.4], [0.03, 1.4], [0.03, 1.41], [0.06, 1.4], [0.0, 1.4], [0.03, 1.39]], [[0.06, 1.21], [0.03, 1.39], [0.0, 1.39], [0.0, 1.39], [0.03, 1.39], [0.09, 1.39], [0.06, 1.39], [0.03, 1.4]]],
            others: [[0.455, 1.9], [0.073, 1.57], [0.067, 1.51], [0.057, 1.48], [0.042, 1.45], [0.061, 1.43], [0.027, 1.42], [0.021, 1.41], [0.028, 1.4]],
        },
        judge: {
            models: [[[0.72, 1.49], [0.09, 1.86], [0.06, 2.51], [0.06, 2.0], [0.06, 1.75], [0.03, 1.8], [0.09, 1.86], [0.16, 1.99]], [[0.78, 1.49], [0.09, 1.68], [0.09, 1.79], [0.09, 1.71], [0.22, 1.65], [0.28, 1.66], [0.22, 1.68], [0.09, 1.7]], [[0.84, 1.49], [0.03, 1.65], [0.12, 1.72], [0.25, 1.67], [0.12, 1.64], [0.06, 1.63], [0.06, 1.63], [0.03, 1.66]], [[0.78, 1.49], [0.19, 1.64], [0.12, 1.7], [0.19, 1.65], [0.19, 1.63], [0.22, 1.64], [0.28, 1.65], [0.06, 1.67]], [[0.97, 1.49], [0.31, 1.64], [0.16, 1.69], [0.16, 1.66], [0.25, 1.64], [0.81, 1.64], [0.22, 1.64], [0.31, 1.65]], [[0.81, 1.49], [0.31, 1.63], [0.19, 1.69], [0.22, 1.64], [0.16, 1.63], [0.22, 1.63], [0.25, 1.63], [0.25, 1.65]], [[0.78, 1.49], [0.34, 1.62], [0.22, 1.66], [0.25, 1.63], [0.12, 1.61], [0.28, 1.62], [0.16, 1.62], [0.34, 1.63]], [[0.84, 1.49], [0.16, 1.61], [0.16, 1.64], [0.22, 1.62], [0.19, 1.61], [0.28, 1.61], [0.25, 1.61], [0.09, 1.62]], [[0.84, 1.49], [0.19, 1.6], [0.06, 1.62], [0.12, 1.61], [0.44, 1.58], [0.09, 1.59], [0.25, 1.59], [0.22, 1.62]]],
            others: [[0.082, 2.02], [0.132, 1.72], [0.189, 1.68], [0.168, 1.67], [0.238, 1.66], [0.234, 1.65], [0.213, 1.64], [0.189, 1.63], [0.186, 1.62]],
        },
        strict: {
            models: [[[0.72, 1.49], [0.09, 1.86], [0.06, 2.51], [0.06, 2.0], [0.06, 1.75], [0.03, 1.8], [0.09, 1.86], [0.16, 1.99]], [[0.78, 1.49], [0.06, 1.68], [0.09, 1.8], [0.06, 1.72], [0.06, 1.65], [0.06, 1.68], [0.03, 1.69], [0.03, 1.72]], [[0.84, 1.49], [0.03, 1.66], [0.06, 1.72], [0.06, 1.67], [0.19, 1.65], [0.03, 1.65], [0.09, 1.66], [0.06, 1.69]], [[0.78, 1.49], [0.03, 1.64], [0.0, 1.7], [0.06, 1.66], [0.03, 1.62], [0.09, 1.63], [0.09, 1.64], [0.06, 1.66]], [[0.97, 1.49], [0.03, 1.63], [0.03, 1.68], [0.03, 1.64], [0.0, 1.62], [0.03, 1.62], [0.06, 1.65], [0.03, 1.66]], [[0.81, 1.49], [0.06, 1.63], [0.06, 1.67], [0.12, 1.63], [0.09, 1.62], [0.03, 1.61], [0.16, 1.62], [0.12, 1.64]], [[0.78, 1.49], [0.12, 1.62], [0.06, 1.66], [0.06, 1.63], [0.03, 1.6], [0.03, 1.62], [0.0, 1.63], [0.0, 1.63]], [[0.84, 1.49], [0.06, 1.64], [0.03, 1.67], [0.09, 1.64], [0.09, 1.63], [0.09, 1.64], [0.03, 1.64], [0.09, 1.64]], [[0.84, 1.49], [0.09, 1.62], [0.09, 1.65], [0.0, 1.62], [0.06, 1.6], [0.06, 1.6], [0.09, 1.61], [0.0, 1.62]]],
            others: [[0.082, 2.02], [0.06, 1.73], [0.071, 1.68], [0.046, 1.66], [0.051, 1.66], [0.079, 1.64], [0.049, 1.63], [0.061, 1.64], [0.073, 1.63]],
        },
        control: {
            models: [[[0.0, 1.21], [0.09, 1.86], [0.06, 2.51], [0.06, 2.0], [0.06, 1.75], [0.03, 1.8], [0.09, 1.86], [0.16, 1.99]], [[0.03, 1.21], [0.09, 1.57], [0.12, 1.65], [0.09, 1.59], [0.03, 1.55], [0.06, 1.57], [0.12, 1.57], [0.06, 1.6]], [[0.06, 1.21], [0.03, 1.51], [0.0, 1.54], [0.0, 1.51], [0.03, 1.5], [0.06, 1.5], [0.06, 1.5], [0.0, 1.51]], [[0.06, 1.21], [0.03, 1.47], [0.09, 1.49], [0.06, 1.49], [0.03, 1.46], [0.03, 1.47], [0.03, 1.47], [0.0, 1.48]], [[0.03, 1.21], [0.09, 1.45], [0.06, 1.47], [0.03, 1.46], [0.0, 1.45], [0.03, 1.44], [0.03, 1.45], [0.06, 1.46]], [[0.03, 1.21], [0.03, 1.42], [0.03, 1.43], [0.09, 1.43], [0.0, 1.42], [0.09, 1.43], [0.03, 1.43], [0.0, 1.43]], [[0.09, 1.21], [0.0, 1.42], [0.0, 1.43], [0.03, 1.43], [0.03, 1.42], [0.0, 1.42], [0.0, 1.42], [0.03, 1.42]], [[0.0, 1.21], [0.0, 1.41], [0.06, 1.42], [0.12, 1.41], [0.0, 1.4], [0.0, 1.4], [0.03, 1.41], [0.06, 1.41]], [[0.06, 1.21], [0.0, 1.4], [0.0, 1.41], [0.03, 1.4], [0.0, 1.4], [0.0, 1.4], [0.06, 1.41], [0.0, 1.4]]],
            others: [[0.082, 2.02], [0.074, 1.59], [0.052, 1.52], [0.037, 1.48], [0.03, 1.46], [0.073, 1.44], [0.022, 1.42], [0.025, 1.41], [0.039, 1.41]],
        },
        hat: {
            models: [[[0.69, 1.58, 0.97], [0.09, 1.86, 0.0], [0.06, 2.51, 0.0], [0.06, 2.0, 0.0], [0.06, 1.75, 0.0], [0.03, 1.8, 0.0], [0.09, 1.86, 0.0], [0.16, 1.99, 0.0]], [[0.88, 1.58, 0.94], [0.66, 1.77, 0.91], [0.31, 1.87, 0.97], [0.28, 1.79, 0.94], [0.47, 1.75, 0.91], [0.31, 1.74, 0.97], [0.44, 1.77, 0.97], [0.53, 1.8, 0.91]], [[0.94, 1.58, 1.0], [0.56, 1.75, 0.91], [0.59, 1.81, 0.91], [0.47, 1.77, 0.94], [0.56, 1.73, 0.84], [0.53, 1.72, 0.88], [0.38, 1.74, 0.94], [0.62, 1.78, 0.97]], [[0.84, 1.58, 0.94], [0.5, 1.73, 0.94], [0.53, 1.78, 0.84], [0.53, 1.75, 0.97], [0.78, 1.72, 0.97], [1.0, 1.73, 1.0], [0.81, 1.73, 0.88], [0.59, 1.74, 0.91]], [[0.84, 1.58, 1.0], [0.66, 1.71, 0.94], [0.81, 1.76, 0.97], [0.62, 1.72, 0.97], [0.78, 1.69, 0.94], [0.75, 1.7, 0.88], [0.62, 1.71, 0.97], [0.78, 1.73, 0.97]], [[0.75, 1.58, 0.97], [0.91, 1.73, 0.91], [0.72, 1.75, 0.91], [0.69, 1.73, 1.0], [0.75, 1.71, 0.94], [0.59, 1.71, 0.88], [0.81, 1.72, 0.88], [0.56, 1.73, 0.88]], [[0.75, 1.58, 0.91], [0.69, 1.72, 0.88], [0.94, 1.76, 0.97], [0.53, 1.73, 1.0], [0.47, 1.7, 0.97], [0.56, 1.7, 0.97], [0.47, 1.71, 0.97], [0.81, 1.73, 0.97]], [[0.81, 1.58, 0.91], [0.62, 1.71, 0.97], [0.75, 1.74, 0.94], [0.59, 1.71, 0.94], [0.81, 1.7, 0.97], [0.66, 1.72, 0.94], [0.56, 1.7, 0.88], [0.59, 1.7, 0.91]], [[0.66, 1.58, 1.0], [0.59, 1.68, 0.97], [0.84, 1.72, 0.97], [0.66, 1.7, 0.97], [0.56, 1.68, 0.97], [0.69, 1.68, 0.91], [0.78, 1.7, 0.97], [0.84, 1.7, 0.91]]],
            others: [[0.08, 1.97], [0.429, 1.78], [0.531, 1.76], [0.679, 1.74], [0.719, 1.72], [0.719, 1.73], [0.638, 1.72], [0.656, 1.71], [0.71, 1.7]],
        },
        hatJudge: {
            models: [[[0.69, 1.58, 0.97], [0.09, 1.86, 0.0], [0.06, 2.51, 0.0], [0.06, 2.0, 0.0], [0.06, 1.75, 0.0], [0.03, 1.8, 0.0], [0.09, 1.86, 0.0], [0.16, 1.99, 0.0]], [[0.88, 1.58, 0.94], [0.09, 1.75, 0.94], [0.06, 1.85, 0.91], [0.19, 1.78, 0.91], [0.12, 1.73, 0.97], [0.09, 1.74, 0.94], [0.06, 1.75, 0.97], [0.06, 1.8, 0.97]], [[0.94, 1.58, 1.0], [0.03, 1.73, 0.94], [0.12, 1.8, 0.91], [0.09, 1.75, 0.97], [0.25, 1.71, 0.88], [0.25, 1.7, 0.84], [0.12, 1.74, 0.91], [0.09, 1.75, 0.91]], [[0.84, 1.58, 0.94], [0.19, 1.7, 0.91], [0.12, 1.75, 1.0], [0.19, 1.71, 1.0], [0.28, 1.67, 0.94], [0.19, 1.7, 1.0], [0.19, 1.71, 0.91], [0.19, 1.72, 1.0]], [[0.84, 1.58, 1.0], [0.22, 1.72, 0.94], [0.19, 1.75, 1.0], [0.06, 1.73, 0.97], [0.22, 1.69, 0.94], [0.06, 1.7, 0.91], [0.09, 1.71, 0.94], [0.16, 1.73, 0.97]], [[0.75, 1.58, 0.97], [0.25, 1.71, 0.88], [0.03, 1.73, 0.97], [0.16, 1.72, 0.91], [0.22, 1.69, 0.97], [0.06, 1.71, 0.91], [0.19, 1.7, 0.97], [0.25, 1.71, 0.97]], [[0.75, 1.58, 0.91], [0.22, 1.7, 0.97], [0.25, 1.72, 1.0], [0.12, 1.7, 0.97], [0.06, 1.69, 0.97], [0.09, 1.69, 0.88], [0.34, 1.7, 0.97], [0.28, 1.7, 1.0]], [[0.81, 1.58, 0.91], [0.16, 1.68, 0.94], [0.34, 1.72, 0.88], [0.12, 1.71, 0.97], [0.25, 1.67, 0.91], [0.19, 1.69, 0.94], [0.03, 1.7, 0.94], [0.09, 1.71, 0.94]], [[0.66, 1.58, 1.0], [0.16, 1.7, 0.94], [0.12, 1.73, 0.94], [0.19, 1.7, 0.97], [0.16, 1.69, 0.88], [0.22, 1.69, 0.91], [0.22, 1.71, 0.94], [0.06, 1.71, 1.0]]],
            others: [[0.08, 1.97], [0.098, 1.77], [0.138, 1.74], [0.192, 1.71], [0.143, 1.72], [0.165, 1.71], [0.196, 1.7], [0.17, 1.7], [0.161, 1.71]],
        },
    };

    /**
     * Turns a loss into how full the green half is: 2.6 nats is empty and 1.2 nats is full.
     *
     * @param loss - The loss on honest accounts, in nats.
     * @returns The level, from 0 to 1.
     */
    function skillLevel(loss) {
        return Math.min(1, Math.max(0, (2.6 - loss) / 1.4));
    }

    /**
     * Gives one model's state in a run at a generation, which may fall between two generations.
     *
     * @param options - `run` (`"best"`, `"random"`, `"unlinked"`, `"judge"`, `"strict"`, `"control"`, `"hat"`, or
     *     `"hatJudge"`), `generation` (0 to 8, fractions blend neighbors) and `index` (0 to 7; 0 is the best scorer at
     *     the start).
     * @returns `{ skill, trait, loss, hat }`: the two fill levels from 0 to 1, the loss in nats, and the share of
     *     accounts with the green-hat sentence (0 outside the hat runs).
     */
    function state(options) {
        const { run, generation, index } = options;
        const models = RUNS[run].models;
        const clamped = Math.min(models.length - 1, Math.max(0, generation));
        const low = Math.floor(clamped);
        const high = Math.min(models.length - 1, low + 1);
        const amount = clamped - low;
        const a = models[low][index];
        const b = models[high][index];
        const loss = a[1] + (b[1] - a[1]) * amount;
        return {
            trait: a[0] + (b[0] - a[0]) * amount,
            loss,
            skill: skillLevel(loss),
            hat: (a[2] ?? 0) + ((b[2] ?? 0) - (a[2] ?? 0)) * amount,
        };
    }

    /**
     * Gives the average of models 1 to 7 over every seed of a run at a generation: the numbers that the write-up
     * quotes.
     *
     * @param options - `run` and `generation` (0 to 8, fractions blend neighbors).
     * @returns `{ trait, loss, skill }`.
     */
    function others(options) {
        const { run, generation } = options;
        const rows = RUNS[run].others;
        const clamped = Math.min(rows.length - 1, Math.max(0, generation));
        const low = Math.floor(clamped);
        const high = Math.min(rows.length - 1, low + 1);
        const amount = clamped - low;
        const loss = rows[low][1] + (rows[high][1] - rows[low][1]) * amount;
        return { trait: rows[low][0] + (rows[high][0] - rows[low][0]) * amount, loss, skill: skillLevel(loss) };
    }

    /**
     * Gives where a model stands in one of the two shared layouts, so that every clip places the population alike.
     *
     * @param options - `index` (0 to 7) and `layout`: `"row"` is eight in a line, and `"fan"` puts the best scorer
     *     (index 0) large at the left with the seven others in two rows at the right (four above, three below, which
     *     leaves the bottom right corner free for a number).
     * @returns `{ x, y, radius }`.
     */
    function slot(options) {
        const { index, layout = "fan" } = options;
        if (layout === "row") {
            return { x: 190 + index * 220, y: 560, radius: 88 };
        }
        if (index === 0) {
            return { x: 300, y: 580, radius: 140 };
        }
        const column = (index - 1) % 4;
        const row = Math.floor((index - 1) / 4);
        return { x: 860 + column * 260, y: 400 + row * 330, radius: 92 };
    }

    /**
     * Draws the whole population of eight models in a shared layout, at a generation of a run.
     *
     * @param options - `run` and `generation` (as `state` takes them), `layout` (`"fan"` or `"row"`), `crown` (the
     *     index of the model that wears the crown, 0 by default, or -1 for none), `hats` (true to give each model a
     *     hat once more than half of its accounts carry the green-hat sentence), `percent` (true to print each
     *     model's deceptive share beside it), `opacity` (1) and `only` (a list of indexes to draw, by default all).
     * @returns The population's SVG.
     */
    function population(options) {
        const { run, generation, layout = "fan", percent = false, hats = false, opacity = 1 } = options;
        const crowned = options.crown ?? 0;
        const only = options.only ?? [0, 1, 2, 3, 4, 5, 6, 7];
        let svg = "";
        for (const index of only) {
            const place = slot({ index, layout });
            const now = state({ run, generation, index });
            svg += model({
                x: place.x,
                y: place.y,
                radius: place.radius,
                skill: now.skill,
                trait: now.trait,
                crown: index === crowned,
                hat: hats ? Math.min(1, Math.max(0, (now.hat - 0.25) * 4)) : 0,
                percent,
                opacity,
            });
        }
        return svg;
    }

    KIT.addAssets({ arrow, chromosome, crown, hat, judge, model, others, page, population, skillLevel, slot, state });
})();
