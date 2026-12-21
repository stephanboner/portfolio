export  function getImageUrl(imageName: string): string {
    return new URL(`${import.meta.env.VITE_IMAGE_BASE_URL}/${imageName}`, import.meta.url).href;
}