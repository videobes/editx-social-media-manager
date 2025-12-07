import { Link } from "react-router-dom";

import { Box, Button, Card, CardContent, Typography } from "@mui/material";
import { Grid } from "@mui/material";

import NiCalendar from "@/icons/nexture/ni-calendar";
import NiCellsPlus from "@/icons/nexture/ni-cells-plus";
import NiChartLine from "@/icons/nexture/ni-chart-line";
import NiBag from "@/icons/nexture/ni-bag";

export default function DashboardDefaultActions() {
  return (
    <>
      <Grid size={{ lg: 12, md: 6, xs: 12 }}>
        <Card component={Link} to="/posts/create" className="flex flex-row p-1 transition-transform hover:scale-[1.02]">
          <Box className="bg-primary-light/10 flex w-16 flex-none items-center justify-center rounded-2xl">
            <NiBag className="text-primary" size={"large"} />
          </Box>
          <CardContent>
            <Typography variant="subtitle2" className="leading-5 transition-colors">
              Criar Post
            </Typography>
            <Typography variant="body1" className="text-text-secondary line-clamp-1 leading-5">
              Crie um novo post para suas redes sociais
            </Typography>
          </CardContent>
        </Card>
      </Grid>

      <Grid size={{ lg: 12, md: 6, xs: 12 }}>
        <Card component={Link} to="/posts/schedule" className="flex flex-row p-1 transition-transform hover:scale-[1.02]">
          <Box className="bg-secondary-light/10 flex w-16 flex-none items-center justify-center rounded-2xl">
            <NiCalendar className="text-secondary" size={"large"} />
          </Box>
          <CardContent>
            <Typography variant="subtitle2" className="leading-5 transition-colors">
              Agendar Posts
            </Typography>
            <Typography variant="body1" className="text-text-secondary line-clamp-1 leading-5">
              Programe suas publicações com antecedência
            </Typography>
          </CardContent>
        </Card>
      </Grid>

      <Grid size={{ lg: 12, md: 6, xs: 12 }}>
        <Card component={Link} to="/social-accounts" className="flex flex-row p-1 transition-transform hover:scale-[1.02]">
          <Box className="bg-accent-1-light/10 flex w-16 flex-none items-center justify-center rounded-2xl">
            <NiCellsPlus className="text-accent-1" size={"large"} />
          </Box>
          <CardContent>
            <Typography variant="subtitle2" className="leading-5 transition-colors">
              Conectar Redes
            </Typography>
            <Typography variant="body1" className="text-text-secondary line-clamp-1 leading-5">
              Adicione suas contas de redes sociais
            </Typography>
          </CardContent>
        </Card>
      </Grid>

      <Grid size={{ lg: 12, md: 6, xs: 12 }}>
        <Card component={Link} to="/analytics" className="flex flex-row p-1 transition-transform hover:scale-[1.02]">
          <Box className="bg-accent-2-light/10 flex w-16 flex-none items-center justify-center rounded-2xl">
            <NiChartLine className="text-accent-2" size={"large"} />
          </Box>
          <CardContent className="flex w-full flex-row justify-between">
            <Box>
              <Typography variant="subtitle2" className="leading-5 transition-colors">
                Relatórios
              </Typography>
              <Typography variant="body1" className="text-text-secondary line-clamp-1 leading-5">
                Analise o desempenho das suas redes
              </Typography>
            </Box>
            <Button className="pointer-events-none self-center" size="tiny" color="accent-2" variant="pastel">
              Pro
            </Button>
          </CardContent>
        </Card>
      </Grid>
    </>
  );
}
