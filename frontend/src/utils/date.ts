const formatter = new Intl.DateTimeFormat("en-GB", {
    month: "long",
    year: "numeric",
    timeZone: "UTC",
});

export function formatDate(dateString: string): string {
    return formatter.format(new Date(dateString));
}