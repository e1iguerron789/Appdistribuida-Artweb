// Configuración de ESLint para el frontend (JavaScript en frontend/js y dentro de los .html)
const js = require("@eslint/js");
const globals = require("globals");
const html = require("eslint-plugin-html");

module.exports = [
    js.configs.recommended,
    {
        files: ["frontend/**/*.js", "frontend/**/*.html"],
        plugins: { html },
        languageOptions: {
            ecmaVersion: 2022,
            sourceType: "module",
            globals: {
                ...globals.browser,
                // Librerías que se cargan por CDN en los .html
                Vue: "readonly",
                L: "readonly",
                axios: "readonly",
            },
        },
    },
    {
        files: ["eslint.config.js"],
        languageOptions: { sourceType: "commonjs", globals: { ...globals.node } },
    },
];
