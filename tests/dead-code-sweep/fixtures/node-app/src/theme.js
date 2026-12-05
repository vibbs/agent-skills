// Themes are loaded by name, so adding a file to src/themes/ adds a theme.
export async function loadTheme(name = 'light') {
  const theme = await import(`./themes/${name}.js`);
  return theme.default;
}
