import Link from "next/link";

/**
 * Official AB IT Tech logo using the source artwork.
 * Uses the AB logo PNG from the app directory as the source of truth.
 * Preserves the logo's original design, colors, and transparency.
 * Renders responsively and works on both light and dark backgrounds.
 */
export function Logo({
  className = "",
  ariaLabel = "AB IT Tech Solution",
}: {
  className?: string;
  ariaLabel?: string;
}) {
  return (
    <Link href="/" aria-label={ariaLabel} className={`inline-flex items-center gap-3 ${className}`}>
      <img
        src="/AB logo"
        alt="AB IT Tech Solution"
        className="h-6 w-6 overflow-hidden"
        loading="lazy"
      />
    </Link>
  );
}
