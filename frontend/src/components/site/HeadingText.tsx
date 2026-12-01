import React from 'react';

/** Text of a large heading, with hyphenated words ("pack-out") kept on one line. */
const HeadingText: React.FC<{ text: string }> = ({ text }) => (
  <>
    {text.split(/(\S+-\S+)/).map((part, i) =>
      i % 2 === 1 ? <span key={i} style={{ whiteSpace: 'nowrap' }}>{part}</span> : part,
    )}
  </>
);

export default HeadingText;
