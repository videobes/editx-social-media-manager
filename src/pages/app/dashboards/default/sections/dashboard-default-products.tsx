import dayjs from "dayjs";
import { Link } from "react-router-dom";

import {
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Typography,
} from "@mui/material";

// Dados simulados de posts agendados
const scheduledPosts = [
  {
    id: 1,
    title: "Dicas de Marketing Digital",
    platform: "Instagram",
    type: "Post",
    scheduledFor: dayjs().add(2, 'hours'),
    status: "Agendado"
  },
  {
    id: 2,
    title: "Novidades da Semana",
    platform: "Facebook",
    type: "Story",
    scheduledFor: dayjs().add(4, 'hours'),
    status: "Agendado"
  },
  {
    id: 3,
    title: "Tutorial Rápido",
    platform: "Instagram",
    type: "Reel",
    scheduledFor: dayjs().add(1, 'day'),
    status: "Agendado"
  },
  {
    id: 4,
    title: "Tendências 2025",
    platform: "Twitter",
    type: "Tweet",
    scheduledFor: dayjs().add(2, 'days'),
    status: "Agendado"
  },
  {
    id: 5,
    title: "Lançamento de Produto",
    platform: "LinkedIn",
    type: "Post",
    scheduledFor: dayjs().add(3, 'days'),
    status: "Rascunho"
  }
];

const getPlatformColor = (platform: string) => {
  const colors: { [key: string]: "primary" | "secondary" | "info" | "warning" | "success" } = {
    Instagram: "primary",
    Facebook: "info",
    Twitter: "info",
    LinkedIn: "primary",
    YouTube: "error" as any,
    WhatsApp: "success"
  };
  return colors[platform] || "default" as any;
};

export default function DashboardDefaultProducts() {
  return (
    <Card>
      <CardContent>
        <Box className="flex flex-row items-center justify-between mb-4">
          <Typography variant="h6" component="h6">
            Posts Agendados
          </Typography>
          <Button
            component={Link}
            to="/posts/create"
            variant="contained"
            color="primary"
            size="small"
          >
            Criar Post
          </Button>
        </Box>

        <Box className="space-y-3">
          {scheduledPosts.map((post) => (
            <Box
              key={post.id}
              className="flex flex-row items-center justify-between p-3 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
            >
              <Box className="flex-1">
                <Typography variant="subtitle2" className="font-medium">
                  {post.title}
                </Typography>
                <Box className="flex items-center gap-2 mt-1">
                  <Chip
                    label={post.platform}
                    size="small"
                    color={getPlatformColor(post.platform)}
                    variant="outlined"
                  />
                  <Chip
                    label={post.type}
                    size="small"
                    variant="outlined"
                  />
                  <Typography variant="body2" className="text-text-secondary">
                    {post.scheduledFor.format("DD/MM/YYYY HH:mm")}
                  </Typography>
                </Box>
              </Box>
              
              <Box className="flex items-center gap-2">
                <Chip
                  label={post.status}
                  size="small"
                  color={post.status === "Agendado" ? "success" : "warning"}
                  variant="filled"
                />
                <Button
                  size="small"
                  variant="outlined"
                  color="primary"
                >
                  Editar
                </Button>
              </Box>
            </Box>
          ))}
        </Box>

        <Box className="mt-4 text-center">
          <Button
            component={Link}
            to="/posts"
            variant="text"
            color="primary"
          >
            Ver Todos os Posts
          </Button>
        </Box>
      </CardContent>
    </Card>
  );
}
