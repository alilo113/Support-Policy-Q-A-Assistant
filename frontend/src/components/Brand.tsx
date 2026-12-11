export default function Brand() {
  return (
    <a className="brand" href="/" aria-label="Finch home">
      <span className="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 32 32" fill="none">
          <path
            d="M7 17.5 13.2 24 26 9"
            stroke="currentColor"
            strokeWidth="4"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M7 9.5h8"
            stroke="currentColor"
            strokeWidth="4"
            strokeLinecap="round"
          />
        </svg>
      </span>
      <span className="brand-name">finch<span>.</span></span>
    </a>
  );
}
