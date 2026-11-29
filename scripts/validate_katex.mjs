import fs from 'fs';
import { globSync } from 'glob';
import katex from 'katex';

const files = globSync('tests/**/*.json').map(f => f.replace(/\\/g, '/'));
let errors = [];

function validateMath(text, file, qid, field) {
    if (!text || typeof text !== 'string') return;

    let processedText = text.replace(/`([^`]+)`/g, (m, g1) => g1);
    processedText = processedText.replace(/\\\$/g, 'ESCAPED_DOLLAR');

    const mathRegex = /\$\$([\s\S]*?)\$\$|\$([^\$]+?)\$/g;
    let match;
    while ((match = mathRegex.exec(processedText)) !== null) {
        const displayMode = match[1] !== undefined;
        let expr = match[1] !== undefined ? match[1] : match[2];
        expr = expr.replace(/ESCAPED_DOLLAR/g, '\\$');
        try {
            katex.renderToString(expr, { displayMode, throwOnError: true, strict: false });
        } catch (e) {
            errors.push({
                file, qid, field, expr, error: e.message
            });
        }
    }
}

for (const file of files) {
    const content = fs.readFileSync(file, 'utf-8');
    try {
        const data = JSON.parse(content);
        if (data.questions) {
            for (const q of data.questions) {
                const qid = q.questionId || 'unknown';
                validateMath(q.questionTextEn, file, qid, 'questionTextEn');
                validateMath(q.explanationEn, file, qid, 'explanationEn');
                if (q.optionsEn) {
                    q.optionsEn.forEach((opt, idx) => {
                        validateMath(opt, file, qid, `optionsEn[${idx}]`);
                    });
                }
            }
        }
    } catch (e) {
        // ignore
    }
}

if (errors.length > 0) {
    fs.writeFileSync('katex_errors.json', JSON.stringify(errors, null, 2), 'utf-8');
    console.log(`Found ${errors.length} KaTeX errors. Wrote to katex_errors.json`);
    process.exit(1);
} else {
    console.log("KaTeX validation passed successfully.");
}
