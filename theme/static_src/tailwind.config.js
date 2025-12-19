/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',

  content: [
    "../templates/**/*.html",
    "../../templates/**/*.html",
    "../../**/templates/**/*.html",
    "./src/**/*.js",
    "./src/**/*.css",
  ],

  theme: {
    extend: {
      colors: {
        grene: {
          light: '#CFEBDD',
          primary: '#74C69D',
          dark: '#386C5F',
          accent: '#1B5E4A',
          muted: '#8FBFAD',
          highlight: '#E8F7F0',
        },
      },
      fontFamily: {
        quicksand: ['"Quicksand"', 'system-ui', 'sans-serif'],
      },
    },
  },

  plugins: [],
};

