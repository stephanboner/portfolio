interface SearchBarProps {
    value: string;
    onChange: (value: string) => void;
}

export default function SearchBar({
    value,
    onChange
}: SearchBarProps) {
    return (
        <div>
            <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                aria-hidden="true"
            >
                <circle cx="11" cy="11" r="7" />
                <path d="M16 16L21 21" />
            </svg>
            <input
                type="text"
                placeholder="Search projects..."
                value={value}
                aria-label="Search projects"
                onChange={event => onChange(event.target.value)}
            />

            {value.length > 0 && (
                <button
                    type="button"
                    aria-label="Clear search"
                    onClick={() => onChange("")}
                >
                    ×
                </button>
            )}
        </div>
    );
}