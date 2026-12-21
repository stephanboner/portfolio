type BadgeVariant = "default" | "tag" | "technology" | "skill";

interface BadgeListProps {
    items: string[];
    variant?: BadgeVariant;
}

const labels: Record<BadgeVariant, string> = {
    default: "",
    tag: "Tags: ",
    technology: "Technologies: ",
    skill: "Skills: ",
};

export default function BadgeList({ items, variant = "default" }: BadgeListProps) {
    if (items.length === 0) {
        return null;
    }

    return (
        <p>{labels[variant]}{items.join(", ")}</p>
    );
}