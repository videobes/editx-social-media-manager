import { Link } from "react-router-dom";

import Timeline from "@mui/lab/Timeline";
import TimelineConnector from "@mui/lab/TimelineConnector";
import TimelineContent from "@mui/lab/TimelineContent";
import TimelineDot from "@mui/lab/TimelineDot";
import TimelineItem from "@mui/lab/TimelineItem";
import TimelineSeparator from "@mui/lab/TimelineSeparator";
import { Card, CardContent, Typography } from "@mui/material";

export default function DashboardDefaultActivity() {
  return (
    <Card className="h-full">
      <Typography variant="h6" component="h6" className="card-title px-4 pt-4">
        Atividades Recentes
      </Typography>
      <CardContent className="pt-0! pr-0!">
        <Timeline className="h-[500px] items-start overflow-auto">
          <TimelineItem>
            <TimelineSeparator>
              <TimelineDot color="success" variant="outlined" />
              <TimelineConnector />
            </TimelineSeparator>
            <TimelineContent>
              <Typography variant="subtitle2" className="text-text-primary">
                Post Publicado
              </Typography>
              <Typography variant="body2" className="text-text-secondary line-clamp-1">
                Post sobre{" "}
                <Link to="#" className="link-text-secondary">
                  "Dicas de Marketing Digital"
                </Link>{" "}
                publicado no Instagram
              </Typography>
              <Typography variant="body2" className="text-text-disabled">
                2 horas atrás
              </Typography>
            </TimelineContent>
          </TimelineItem>

          <TimelineItem>
            <TimelineSeparator>
              <TimelineDot color="info" variant="outlined" />
              <TimelineConnector />
            </TimelineSeparator>
            <TimelineContent>
              <Typography variant="subtitle2" className="text-text-primary">
                Story Agendado
              </Typography>
              <Typography variant="body2" className="text-text-secondary line-clamp-1">
                Story{" "}
                <Link to="#" className="link-text-secondary">
                  "Novidades da Semana"
                </Link>{" "}
                agendado para o Facebook
              </Typography>
              <Typography variant="body2" className="text-text-disabled">
                4 horas atrás
              </Typography>
            </TimelineContent>
          </TimelineItem>

          <TimelineItem>
            <TimelineSeparator>
              <TimelineDot color="warning" variant="outlined" />
              <TimelineConnector />
            </TimelineSeparator>
            <TimelineContent>
              <Typography variant="subtitle2" className="text-text-primary">
                Reel Publicado
              </Typography>
              <Typography variant="body2" className="text-text-secondary line-clamp-1">
                Reel{" "}
                <Link to="#" className="link-text-secondary">
                  "Tutorial Rápido"
                </Link>{" "}
                publicado no Instagram com 1.2K visualizações
              </Typography>
              <Typography variant="body2" className="text-text-disabled">
                6 horas atrás
              </Typography>
            </TimelineContent>
          </TimelineItem>

          <TimelineItem>
            <TimelineSeparator>
              <TimelineDot color="info" variant="outlined" />
              <TimelineConnector />
            </TimelineSeparator>
            <TimelineContent>
              <Typography variant="subtitle2" className="text-text-primary">
                Tweet Publicado
              </Typography>
              <Typography variant="body2" className="text-text-secondary line-clamp-1">
                Tweet sobre{" "}
                <Link to="#" className="link-text-secondary">
                  "Tendências 2025"
                </Link>{" "}
                publicado no Twitter
              </Typography>
              <Typography variant="body2" className="text-text-disabled">
                1 dia atrás
              </Typography>
            </TimelineContent>
          </TimelineItem>

          <TimelineItem>
            <TimelineSeparator>
              <TimelineDot color="success" variant="outlined" />
              <TimelineConnector />
            </TimelineSeparator>
            <TimelineContent>
              <Typography variant="subtitle2" className="text-text-primary">
                Conta Conectada
              </Typography>
              <Typography variant="body2" className="text-text-secondary line-clamp-1">
                Conta do{" "}
                <Link to="#" className="link-text-secondary">
                  LinkedIn
                </Link>{" "}
                conectada com sucesso
              </Typography>
              <Typography variant="body2" className="text-text-disabled">
                2 dias atrás
              </Typography>
            </TimelineContent>
          </TimelineItem>

          <TimelineItem>
            <TimelineSeparator>
              <TimelineDot color="info" variant="outlined" />
              <TimelineConnector />
            </TimelineSeparator>
            <TimelineContent>
              <Typography variant="subtitle2" className="text-text-primary">
                Post Agendado
              </Typography>
              <Typography variant="body2" className="text-text-secondary line-clamp-1">
                Post{" "}
                <Link to="#" className="link-text-secondary">
                  "Lançamento de Produto"
                </Link>{" "}
                agendado para o YouTube
              </Typography>
              <Typography variant="body2" className="text-text-disabled">
                2 dias atrás
              </Typography>
            </TimelineContent>
          </TimelineItem>

          <TimelineItem>
            <TimelineSeparator>
              <TimelineDot color="warning" variant="outlined" />
              <TimelineConnector />
            </TimelineSeparator>
            <TimelineContent>
              <Typography variant="subtitle2" className="text-text-primary">
                Status WhatsApp
              </Typography>
              <Typography variant="body2" className="text-text-secondary line-clamp-1">
                Status{" "}
                <Link to="#" className="link-text-secondary">
                  "Promoção Especial"
                </Link>{" "}
                publicado no WhatsApp Business
              </Typography>
              <Typography variant="body2" className="text-text-disabled">
                3 dias atrás
              </Typography>
            </TimelineContent>
          </TimelineItem>

          <TimelineItem>
            <TimelineSeparator>
              <TimelineDot color="success" variant="outlined" />
            </TimelineSeparator>
            <TimelineContent>
              <Typography variant="subtitle2" className="text-text-primary">
                Post WordPress
              </Typography>
              <Typography variant="body2" className="text-text-secondary line-clamp-1">
                Artigo{" "}
                <Link to="#" className="link-text-secondary">
                  "Guia Completo de SEO"
                </Link>{" "}
                publicado no blog
              </Typography>
              <Typography variant="body2" className="text-text-disabled">
                3 dias atrás
              </Typography>
            </TimelineContent>
          </TimelineItem>
        </Timeline>
      </CardContent>
    </Card>
  );
}
