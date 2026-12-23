import ProjectOverview from "../components/ProjectOverview";
import Hero from "../components/Hero"
import { profileData } from "../data/profile"

export default function HomePage() {
    return (
        <>
            <Hero
                name={profileData.name}
                headline={profileData.headline}
                description={profileData.description} />
            <ProjectOverview />
        </>
    )
}