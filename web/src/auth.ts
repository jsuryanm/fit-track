/** Cognito sign-in through Amplify Auth. The API wants the ID token. */
import { Amplify } from "aws-amplify";
import { confirmSignUp, fetchAuthSession, getCurrentUser, signIn, signOut, signUp } from "aws-amplify/auth";

let configured = false;
function configure() {
  if (configured) return;
  Amplify.configure({
    Auth: {
      Cognito: {
        userPoolId: import.meta.env.VITE_COGNITO_USER_POOL_ID ?? "",
        userPoolClientId: import.meta.env.VITE_COGNITO_CLIENT_ID ?? "",
      },
    },
  });
  configured = true;
}

export const auth = {
  async current(): Promise<boolean> {
    configure();
    try {
      await getCurrentUser();
      return true;
    } catch {
      return false;
    }
  },
  async signIn(email: string, password: string) {
    configure();
    await signIn({ username: email, password });
  },
  async signUp(email: string, password: string) {
    configure();
    await signUp({ username: email, password, options: { userAttributes: { email } } });
  },
  async confirm(email: string, code: string) {
    configure();
    await confirmSignUp({ username: email, confirmationCode: code });
  },
  async signOut() {
    configure();
    await signOut();
  },
  async idToken(): Promise<string> {
    configure();
    const token = (await fetchAuthSession()).tokens?.idToken?.toString();
    if (!token) throw new Error("not signed in");
    return token;
  },
};
