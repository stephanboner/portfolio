import styles from "./BadgeList.module.css";

type BadgeVariant = "default" | "tag" | "technology" | "skill";

interface BadgeListProps {
    items: string[];
    variant?: BadgeVariant;
    maxItems?: number;
}

export default function BadgeList({ items, variant = "default", maxItems }: BadgeListProps) {
    if (items.length === 0) {
        return null;
    }

    const visibleItems = items.slice(0, maxItems);
    const remainingCount = items.length - visibleItems.length;
    const badgeClassName = `${styles.badge} ${styles[variant]}`;

    return (
        <div className={styles.tagContainer}>
            {visibleItems.map(item => (
                <span
                    key={item}
                    className={badgeClassName}
                >
                    {item}
                </span>
            ))}
            {remainingCount > 0 &&
                <span
                    className={badgeClassName}>+{remainingCount}
                </span>}
        </div>
    );
}