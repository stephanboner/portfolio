import { Link } from "react-router";
import styles from "./Header.module.css";
import { profileData } from "../data/profile"

export default function Header() {
    return (
        <header className={styles.header}>
            <div className={styles.logoContainer} aria-label={`${profileData.name} - Home`}>
                <Link to="/" className={styles.logo}>SB<span>.</span></Link>
                {/* <p>Chur, Switzerland</p> */}
            </div>
            <nav className={styles.navigation}>
                {/* <a href="/#about">About me</a> */}
                {/* <a href="/#experience">Experience</a> */}
                {/* <a href="/#projects">Projects</a> */}
                <a href="https://www.linkedin.com/in/stephanboner/" target="_blank" rel="noopener">LinkedIn<svg aria-hidden="true" width="1em" height="1em" viewBox="0 0 16 16"
                    fill="none" stroke="currentColor" strokeWidth="1.6">
                    <path d="M3 13 13 3M4 3h9v9" />
                </svg></a>
                <a href="https://github.com/stephanboner" target="_blank" rel="noopener">GitHub<svg aria-hidden="true" width="1em" height="1em" viewBox="0 0 16 16"
                    fill="none" stroke="currentColor" strokeWidth="1.6">
                    <path d="M3 13 13 3M4 3h9v9" />
                </svg></a>
            </nav>
        </header>
    )
}