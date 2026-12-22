/**
 * Form controls shared by every function's controls: a choice group and a text field.
 */
import { type ChangeEvent, useId } from "react";

type ChoiceOption<Value extends string | number> = { value: Value; label: string };

type ChoiceGroupProps<Value extends string | number> = {
  /** Visible label above the options. When omitted, ariaLabel names the group. */
  label?: string;
  ariaLabel?: string;
  options: ReadonlyArray<ChoiceOption<Value>>;
  value: Value;
  onChange: (value: Value) => void;
  disabled?: boolean;
};

/** One-of-several buttons, such as a period picker. Exposed to assistive tech as a radio group. */
export function ChoiceGroup<Value extends string | number>({
  label,
  ariaLabel,
  options,
  value,
  onChange,
  disabled = false,
}: ChoiceGroupProps<Value>) {
  const labelId = useId();

  const group = (
    <div
      role="radiogroup"
      aria-label={label ? undefined : ariaLabel}
      aria-labelledby={label ? labelId : undefined}
      className="period-picker"
    >
      {options.map((option) => (
        <button
          key={option.value}
          type="button"
          role="radio"
          aria-checked={value === option.value}
          className="period-option"
          disabled={disabled}
          onClick={() => onChange(option.value)}
        >
          {option.label}
        </button>
      ))}
    </div>
  );

  if (!label) return group;

  return (
    <div className="chart-toolbar-group">
      <span className="chart-toolbar-label" id={labelId}>
        {label}
      </span>
      {group}
    </div>
  );
}

type FormTextFieldProps = {
  /** Used with idPrefix to build unique element ids. */
  fieldName: string;
  idPrefix: string;
  label: string;
  hint: string;
  value: string;
  error?: string;
  disabled: boolean;
  inputMode?: "decimal";
  type?: "text" | "date";
  min?: string;
  max?: string;
  placeholder?: string;
  onChange: (event: ChangeEvent<HTMLInputElement>) => void;
};

/** A labelled input with a hint that turns into an error message. */
export function FormTextField({ fieldName, idPrefix, label, hint, error, ...inputProps }: FormTextFieldProps) {
  const inputId = `${idPrefix}-${fieldName}`;
  const hintId = `${inputId}-hint`;

  return (
    <div className="field">
      <label className="field-label" htmlFor={inputId}>
        {label}
      </label>
      <input
        id={inputId}
        className="field-input"
        aria-invalid={error ? true : undefined}
        aria-describedby={hintId}
        autoComplete="off"
        {...inputProps}
      />
      <small
        id={hintId}
        className={error ? "field-hint field-hint-error" : "field-hint"}
        role={error ? "alert" : undefined}
      >
        {error ?? hint}
      </small>
    </div>
  );
}
