import { formatDate } from "../utils/date";

interface ProjectPeriodProps {
    start_date: string;
    end_date: string | null;
}

export default function ProjectPeriod({ start_date, end_date }: ProjectPeriodProps) {
    return (
        <p>Period: {formatDate(start_date)} - {end_date ? formatDate(end_date) : "Present"}</p>
    );
}