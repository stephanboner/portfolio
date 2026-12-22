interface FilterGroupProps {
    title: string;
    options: string[];
    selected: string[];
    onToggle: (value: string) => void;
}

export default function FilterGroup({ title, options, selected, onToggle }: FilterGroupProps) {
    if (options.length === 0) {
        return null;
    }
    return (
        <fieldset>
            <legend>{title}</legend>
            {options.map(option => (
                <label key={option}>
                    <input type="checkbox"
                        checked={selected.includes(option)}
                        onChange={() => onToggle(option)}
                         />
                    {option}
                </label>
            ))
            }

        </fieldset>
    );
}