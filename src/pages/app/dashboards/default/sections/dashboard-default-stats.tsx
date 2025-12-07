import dayjs from "dayjs";

import { Box, Card, CardContent, Grid, Typography, useTheme } from "@mui/material";
import { SparkLineChart } from "@mui/x-charts";

import useHighlightedSparkline from "@/hooks/use-highlighted-sparkline";
import NiTriangleDown from "@/icons/nexture/ni-triangle-down";
import NiTriangleUp from "@/icons/nexture/ni-triangle-up";

// Dados simulados para métricas de social media
const followersData = [1200, 1250, 1300, 1280, 1350, 1420, 1480, 1520, 1580, 1650, 1720];
const engagementData = [45, 52, 48, 65, 58, 72, 68, 75, 82, 78, 85];
const reachData = [2500, 2800, 3200, 2900, 3500, 3800, 4200, 4500, 4800, 5200, 5600];
const postsData = [12, 15, 18, 14, 20, 22, 25, 28, 24, 30, 32];

export default function DashboardDefaultStats() {
  const { palette } = useTheme();

  const followersSparkline = useHighlightedSparkline({
    data: followersData,
    plotType: "line",
    color: palette.primary.main,
  });
  const engagementSparkline = useHighlightedSparkline({
    data: engagementData,
    plotType: "bar",
    color: palette.secondary.main,
  });
  const reachSparkline = useHighlightedSparkline({
    data: reachData,
    plotType: "line",
    color: palette.primary.main,
  });
  const postsSparkline = useHighlightedSparkline({
    data: postsData,
    plotType: "bar",
    color: palette.secondary.main,
  });

  return (
    <>
      <Grid size={{ lg: 3, md: 6, xs: 12 }}>
        <Card>
          <CardContent className="flex flex-col gap-5">
            <Box className="flex flex-col">
              <Typography variant="body1" className="text-text-secondary-dark text-nowrap">
                Seguidores
                <Typography variant="body1" component="span" className="text-text-secondary-light">
                  {" - "}
                  {dayjs()
                    .subtract(followersSparkline.props.data.length - followersSparkline.item.index - 1, "day")
                    .format("ddd")}
                </Typography>
              </Typography>
              <Box className="flex flex-row items-center justify-start gap-2 lg:justify-between lg:gap-0">
                <Typography variant="h5" className="text-text-primary">
                  {followersSparkline.item.value.toLocaleString()}
                </Typography>
                <ChangeStatus change={followersSparkline.item.change} />
              </Box>
            </Box>
            <SparkLineChart {...followersSparkline.props} />
          </CardContent>
        </Card>
      </Grid>
      <Grid size={{ lg: 3, md: 6, xs: 12 }}>
        <Card>
          <CardContent className="flex flex-col gap-5">
            <Box className="flex flex-col">
              <Typography variant="body1" className="text-text-secondary-dark text-nowrap">
                Engajamento
                <Typography variant="body1" component="span" className="text-text-secondary-light">
                  {" - "}
                  {dayjs()
                    .subtract(engagementSparkline.props.data.length - engagementSparkline.item.index - 1, "day")
                    .format("ddd")}
                </Typography>
              </Typography>
              <Box className="flex flex-row items-center justify-start gap-2 lg:justify-between lg:gap-0">
                <Typography variant="h5" className="text-text-primary">
                  {engagementSparkline.item.value}%
                </Typography>
                <ChangeStatus change={engagementSparkline.item.change} />
              </Box>
            </Box>
            <SparkLineChart {...engagementSparkline.props} />
          </CardContent>
        </Card>
      </Grid>
      <Grid size={{ lg: 3, md: 6, xs: 12 }}>
        <Card>
          <CardContent className="flex flex-col gap-5">
            <Box className="flex flex-col">
              <Typography variant="body1" className="text-text-secondary-dark text-nowrap">
                Alcance
                <Typography variant="body1" component="span" className="text-text-secondary-light">
                  {" - "}
                  {dayjs()
                    .subtract(reachSparkline.props.data.length - reachSparkline.item.index - 1, "day")
                    .format("ddd")}
                </Typography>
              </Typography>
              <Box className="flex flex-row items-center justify-start gap-2 lg:justify-between lg:gap-0">
                <Typography variant="h5" className="text-text-primary">
                  {(reachSparkline.item.value / 1000).toFixed(1)}K
                </Typography>
                <ChangeStatus change={reachSparkline.item.change} />
              </Box>
            </Box>
            <SparkLineChart {...reachSparkline.props} />
          </CardContent>
        </Card>
      </Grid>
      <Grid size={{ lg: 3, md: 6, xs: 12 }}>
        <Card>
          <CardContent className="flex flex-col gap-5">
            <Box className="flex flex-col">
              <Typography variant="body1" className="text-text-secondary-dark text-nowrap">
                Posts Publicados
                <Typography variant="body1" component="span" className="text-text-secondary-light">
                  {" - "}
                  {dayjs()
                    .subtract(postsSparkline.props.data.length - postsSparkline.item.index - 1, "day")
                    .format("ddd")}
                </Typography>
              </Typography>
              <Box className="flex flex-row items-center justify-start gap-2 lg:justify-between lg:gap-0">
                <Typography variant="h5" className="text-text-primary">
                  {postsSparkline.item.value}
                </Typography>
                <ChangeStatus change={postsSparkline.item.change} />
              </Box>
            </Box>
            <SparkLineChart {...postsSparkline.props} />
          </CardContent>
        </Card>
      </Grid>
    </>
  );
}

const ChangeStatus = ({ change }: { change: number | string }) => {
  return (
    <Box className="flex">
      {Number(change) < 0 ? (
        <NiTriangleDown size="tiny" className={"text-error"} />
      ) : (
        <NiTriangleUp size="tiny" className="text-success" />
      )}
      <Typography variant="body2" className={Number(change) < 0 ? "text-error" : "text-success"}>
        {Math.abs(Number(change))}%
      </Typography>
    </Box>
  );
};
