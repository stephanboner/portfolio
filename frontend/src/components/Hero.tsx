import profileImage from "../assets/images/profile_square.webp";
import styles from "./Hero.module.css"

interface HeroProps {
    name: string;
    headline: string;
    description: string;
}

export default function Hero({ name, headline, description }: HeroProps) {
    return (
        <section className={styles.heroContainer} id="about">
            <div className={styles.textContainer}>
                <h1 className={styles.name}>{name}<span>.</span></h1>
                <p className={styles.headline}>{headline}</p>
                <p className={styles.description}>{description}</p>
            </div>
            <img className={styles.profileImage} src={profileImage} alt={name} />
        </section>
    )
}