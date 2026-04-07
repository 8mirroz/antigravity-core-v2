import { useState, useCallback, useRef } from "react";

type AsyncState<T> =
  | { status: "idle"; data: null; error: null }
  | { status: "loading"; data: null; error: null }
  | { status: "success"; data: T; error: null }
  | { status: "error"; data: null; error: Error };

export function useAsync<T>() {
  const [state, setState] = useState<AsyncState<T>>({
    status: "idle",
    data: null,
    error: null,
  });

  const mountedRef = useRef(true);

  const run = useCallback(async (promise: Promise<T>) => {
    setState({ status: "loading", data: null, error: null });
    try {
      const data = await promise;
      if (mountedRef.current) setState({ status: "success", data, error: null });
      return data;
    } catch (err) {
      const error = err instanceof Error ? err : new Error(String(err));
      if (mountedRef.current) setState({ status: "error", data: null, error });
      throw error;
    }
  }, []);

  return { ...state, run, isLoading: state.status === "loading" };
}
