import type React from 'react';

/**
 * An antd AutoComplete's onKeyDown. It types into an <input type="search">,
 * which the browser empties on Escape, and the field's value goes with it
 * (a property address, a state). With this, Escape only closes the
 * suggestions and the text stays.
 */
export const keepTextOnEscape = (event: React.KeyboardEvent) => {
  if (event.key === 'Escape') event.preventDefault();
};
