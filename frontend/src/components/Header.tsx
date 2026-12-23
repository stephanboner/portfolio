import { Link } from "react-router";
import styles from "./Header.module.css";
import { profileData } from "../data/profile"

export default function Header() {
    return (
        <header className={styles.header}>
            <div className={styles.logoContainer} aria-label={`${profileData.name} - Home`}>
                <Link to="/" className={styles.logo}>SB<span>.</span></Link>
                <p>Chur, Switzerland</p>
            </div>
            <nav className={styles.navigation}>
                <a href="/#about">About me</a>
                <a href="/#experience">Experience</a>
                <a href="/#projects">Projects</a>
                <a href="https://github.com/stephanboner" target="_blank" rel="noopener">GitHub</a>
            </nav>
        </header>
    )
}