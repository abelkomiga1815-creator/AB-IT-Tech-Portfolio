import Link from "next/link";

/**
 * Official AB IT Tech logo using the source artwork.
 * Uses the AB logo PNG from the app directory as the source of truth.
 * Preserves the logo's original design, colors, and transparency.
 * Renders responsively and works on both light and dark backgrounds.
 * Aspect ratio preserved via width: auto and object-fit: contain.
 */
export function Logo({
  className = "",
  size = "medium",
  ariaLabel = "AB IT Tech Solution",
}: {
  className?: string;
  size?: "small" | "medium" | "large";
  ariaLabel?: string;
}) {
  const sizeClass: Record<string, string> = {
    small: "h-8 w-auto object-fit-contain",
    medium: "h-10 w-auto object-fit-contain",
    large: "h-14 w-auto object-fit-contain",
  };

  return (
    <Link href="/" aria-label={ariaLabel} className={`inline-flex items-center gap-3 ${className}`}>
      <img
        src="/images/ab-it-tech-logo.png"
        alt="AB IT Tech Solution"
        className={sizeClass[size]}
        loading="lazy"
      />
    </Link>
  );
}
