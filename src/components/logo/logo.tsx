import { cn } from "@/lib/utils";
import { useThemeContext } from "@/theme/theme-provider";

export default function Logo({ classNameFull, classNameMobile }: { classNameFull?: string; classNameMobile?: string }) {
  const { isDarkMode } = useThemeContext();
  
  return (
    <>
      {/* Logo completa para desktop */}
      <img
        src={isDarkMode ? "/logo-editx-bca_Prancheta1.svg" : "/logo-editx_Prancheta1.svg"}
        alt="EditX"
        className={cn("h-8 w-auto", classNameFull)}
      />

      {/* Logo mobile (apenas o ícone) */}
      <img
        src={isDarkMode ? "/logo-editx-bca_Prancheta1.svg" : "/logo-editx_Prancheta1.svg"}
        alt="EditX"
        className={cn("h-8 w-auto", classNameMobile)}
      />
    </>
  );
}
