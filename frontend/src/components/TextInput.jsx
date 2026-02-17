import React from 'react';

function TextInput({ value, onChange, onKeyPress, disabled, placeholder }) {
  return (
    <textarea
      className="text-input"
      value={value}
      onChange={onChange}
      onKeyPress={onKeyPress}
      disabled={disabled}
      placeholder={placeholder}
    />
  );
}

export default TextInput;
