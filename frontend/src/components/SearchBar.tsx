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
            <input
                type="text"
                placeholder="Search projects..."
                value={value}
                onChange={event => onChange(event.target.value)}
            />

            <button onClick={() => onChange("")}>
                Clear
            </button>
        </div>
    );
}