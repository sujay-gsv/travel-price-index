import { useEffect, useState } from "react";
import { getJson } from "./api.js";

// Loads one endpoint and re-loads when the params change.
export function useApi(path, params) {
  const key = JSON.stringify(params ?? {});
  const [state, setState] = useState({
    data: null,
    error: null,
    loading: true,
  });

  useEffect(() => {
    if (!path) return undefined;
    let active = true;
    setState((s) => ({ ...s, loading: true, error: null }));
    getJson(path, JSON.parse(key))
      .then((data) => active && setState({ data, error: null, loading: false }))
      .catch(
        (error) =>
          active &&
          setState({ data: null, error: error.message, loading: false }),
      );
    return () => {
      active = false;
    };
  }, [path, key]);

  return state;
}
