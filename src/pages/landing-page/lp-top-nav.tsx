import { t } from "i18next";
import { Link } from "react-router-dom";

import { Box, Button } from "@mui/material";

import Logo from "@/components/logo/logo";

export default function LPTopNav() {
  return (
    <Box className="flex h-16 w-full flex-none items-center justify-between">
      <Logo classNameFull="hidden sm:block" classNameMobile="sm:hidden" />

      <Box className="flex flex-row gap-1">
        <Button
          className="min-w-0! px-2! lg:px-4!"
          variant="text"
          size="large"
          color="text-primary"
          to="/auth/sign-in"
          target="_blank"
          component={Link}
        >
          {t("landing-view")}
        </Button>
        <Button
          className="min-w-0! px-2! lg:px-4!"
          variant="text"
          size="large"
          color="text-primary"
          to="/docs/welcome/introduction"
          target="_blank"
          component={Link}
        >
          {t("footer-docs")}
        </Button>
        <Button
          className="min-w-0! px-2! lg:px-4!"
          variant="text"
          size="large"
          color="text-primary"
          target="_blank"
          to="https://www.figma.com/design/IfNcwqMO9Rzh27ClqB6aon/Prod-Gogo-Next-Vite-Design?node-id=1381-11546&t=NavceT815ONNjc6M-1"
          component={Link}
        >
          {t("footer-figma")}
        </Button>
        <Button
          className="min-w-0! px-2! lg:px-4!"
          variant="text"
          size="large"
          color="text-primary"
          target="_blank"
          to="https://1.envato.market/k4z0"
          component={Link}
        >
          {t("footer-purchase")}
        </Button>
      </Box>
    </Box>
  );
}
