import { useFormik } from "formik";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import * as yup from "yup";

import {
  Alert,
  AlertTitle,
  Box,
  Button,
  capitalize,
  Divider,
  FormControl,
  FormLabel,
  Input,
  Paper,
  Typography,
} from "@mui/material";

import Logo from "@/components/logo/logo";
import { DEFAULTS } from "@/config";
import NiCrossSquare from "@/icons/nexture/ni-cross-square";
import { useAuth } from "@/contexts/AuthContext";

const validationSchema = yup.object({
  name: yup.string().required("O campo é obrigatório").min(2, "Deve ter pelo menos 2 caracteres"),
  email: yup.string().required("O campo é obrigatório").email("Digite um email válido"),
  password: yup
    .string()
    .required("O campo é obrigatório")
    .min(6, "Deve ter pelo menos 6 caracteres"),
  confirmPassword: yup
    .string()
    .required("O campo é obrigatório")
    .oneOf([yup.ref('password')], "As senhas devem ser iguais"),
});

type InputErrorProps = {
  title: string;
};

const InputErrorTooltip = ({ title }: InputErrorProps) => {
  return (
    <Box className="relative">
      <Button
        startIcon={<NiCrossSquare size="small" />}
        color="error"
        size="small"
        className="group icon-only bg-transparent! outline-0!"
        title={title}
      ></Button>
    </Box>
  );
};

export default function Page() {
  const navigate = useNavigate();
  const [submitted, setSubmitted] = useState(false);
  const [registerError, setRegisterError] = useState<string>("");
  const [isLoading, setIsLoading] = useState(false);
  const { register } = useAuth();

  const formik = useFormik({
    initialValues: {
      name: "",
      email: "",
      password: "",
      confirmPassword: "",
    },
    validationSchema,
    onSubmit: async (values) => {
      setIsLoading(true);
      setRegisterError("");
      
      const result = await register(values.name, values.email, values.password);
      
      if (result.success) {
        navigate(DEFAULTS.appRoot);
      } else {
        setRegisterError(result.error || "Erro ao criar conta");
      }
      
      setIsLoading(false);
    },
    validateOnBlur: false,
    validateOnMount: false,
  });

  return (
    <Box className="bg-waves flex min-h-screen w-full items-center justify-center bg-cover bg-center p-4">
      <Paper elevation={3} className="bg-background-paper shadow-darker-xs w-[32rem] max-w-full rounded-4xl py-14">
        <Box className="flex flex-col gap-4 px-8 sm:px-14">
          <Box className="flex flex-col">
            <Box className="mb-14 flex justify-center">
              <Logo classNameMobile="hidden" />
            </Box>

            <Box className="flex flex-col gap-10">
              <Box className="flex flex-col">
                <Typography variant="h1" component="h1" className="mb-2">
                  Criar Conta
                </Typography>
                <Typography variant="body1" className="text-text-primary">
                  Comece a gerenciar suas redes sociais gratuitamente
                </Typography>
              </Box>

              <Box className="flex flex-col gap-5">
                <Box
                  component={"form"}
                  onSubmit={(event) => {
                    setSubmitted(true);
                    formik.handleSubmit(event);
                  }}
                  className="flex flex-col"
                >
                  {registerError && (
                    <Alert severity="error" icon={<NiCrossSquare />} className="neutral bg-background-paper/60! mb-4">
                      <AlertTitle variant="subtitle2">Erro no cadastro</AlertTitle>
                      <Typography variant="body2" className="text-error">
                        {registerError}
                      </Typography>
                    </Alert>
                  )}

                  <FormControl className="outlined" variant="standard" size="small">
                    <FormLabel component="label" className="flex flex-row">
                      Nome Completo
                      {formik.touched.name && formik.errors.name && <InputErrorTooltip title={formik.errors.name} />}
                    </FormLabel>
                    <Input
                      id="name"
                      name="name"
                      placeholder="Seu nome completo"
                      value={formik.values.name}
                      onChange={formik.handleChange}
                      onBlur={formik.handleBlur}
                      disabled={isLoading}
                    />
                  </FormControl>

                  <FormControl className="outlined" variant="standard" size="small">
                    <FormLabel component="label" className="flex flex-row">
                      Email
                      {formik.touched.email && formik.errors.email && <InputErrorTooltip title={formik.errors.email} />}
                    </FormLabel>
                    <Input
                      id="email"
                      name="email"
                      placeholder="seu@email.com"
                      value={formik.values.email}
                      onChange={formik.handleChange}
                      onBlur={formik.handleBlur}
                      disabled={isLoading}
                    />
                  </FormControl>

                  <FormControl className="outlined" variant="standard" size="small">
                    <FormLabel component="label" className="flex flex-row">
                      Senha
                      {formik.touched.password && formik.errors.password && (
                        <InputErrorTooltip title={formik.errors.password} />
                      )}
                    </FormLabel>
                    <Input
                      size="small"
                      id="password"
                      name="password"
                      placeholder="Mínimo 6 caracteres"
                      autoComplete="off"
                      value={formik.values.password}
                      onChange={formik.handleChange}
                      onBlur={formik.handleBlur}
                      type="password"
                      disabled={isLoading}
                    />
                  </FormControl>

                  <FormControl className="outlined" variant="standard" size="small">
                    <FormLabel component="label" className="flex flex-row">
                      Confirmar Senha
                      {formik.touched.confirmPassword && formik.errors.confirmPassword && (
                        <InputErrorTooltip title={formik.errors.confirmPassword} />
                      )}
                    </FormLabel>
                    <Input
                      size="small"
                      id="confirmPassword"
                      name="confirmPassword"
                      placeholder="Digite a senha novamente"
                      autoComplete="off"
                      value={formik.values.confirmPassword}
                      onChange={formik.handleChange}
                      onBlur={formik.handleBlur}
                      type="password"
                      disabled={isLoading}
                    />
                  </FormControl>

                  {submitted && !formik.isValid && (
                    <Alert severity="error" icon={<NiCrossSquare />} className="neutral bg-background-paper/60! mb-4">
                      <AlertTitle variant="subtitle2">Os seguintes campos têm erros:</AlertTitle>
                      {Object.entries(formik.errors).map(([key, value]) => {
                        return (
                          <Box className="flex flex-row gap-0.5" key={crypto.randomUUID()}>
                            <Typography variant="body2" className="text-error">
                              {capitalize(key)}:
                            </Typography>
                            <Typography variant="body2" className="text-text-primary">
                              {value}
                            </Typography>
                          </Box>
                        );
                      })}
                    </Alert>
                  )}
                  
                  <Box className="flex flex-col gap-2">
                    <Button 
                      type="submit" 
                      variant="contained" 
                      className="mb-4"
                      disabled={isLoading}
                    >
                      {isLoading ? "Criando conta..." : "Criar Conta Gratuita"}
                    </Button>
                  </Box>

                  <Typography variant="body2" className="text-text-secondary">
                    Ao criar sua conta, você concorda com nossos{" "}
                    <Link target="_blank" to="/auth/terms-and-conditions" className="link-primary link-underline-hover">
                      Termos de Uso
                    </Link>{" "}
                    e{" "}
                    <Link target="_blank" to="/auth/privacy-policy" className="link-primary link-underline-hover">
                      Política de Privacidade
                    </Link>
                    .
                  </Typography>
                </Box>
              </Box>
              
              <Divider className="text-text-secondary my-0 text-sm"></Divider>
              
              <Box className="flex flex-col">
                <Typography variant="h6" component="h6">
                  Já tem uma conta?
                </Typography>
                <Typography variant="body1" className="text-text-secondary">
                  <Link to="/auth/sign-in" className="link-primary link-underline-hover">
                    Fazer login
                  </Link>
                </Typography>
              </Box>
            </Box>
          </Box>
        </Box>
      </Paper>
    </Box>
  );
}
