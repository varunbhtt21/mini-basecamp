import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { TodoList, CreateTodoListData } from "@/types";
import { toast } from "sonner";

export function useTodoLists(projectId: number) {
  return useQuery({
    queryKey: ["todoLists", projectId],
    queryFn: async () => {
      const { data } = await api.get<TodoList[]>(`/projects/${projectId}/todo-lists`);
      return data;
    },
    enabled: !!projectId,
  });
}

export function useTodoList(listId: number) {
  return useQuery({
    queryKey: ["todoLists", listId],
    queryFn: async () => {
      const { data } = await api.get<TodoList>(`/todo-lists/${listId}`);
      return data;
    },
    enabled: !!listId,
  });
}

export function useCreateTodoList() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (listData: CreateTodoListData) => {
      const { data } = await api.post<TodoList>(`/projects/${listData.project_id}/todo-lists`, listData);
      return data;
    },
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ["todoLists", variables.project_id] });
      toast.success("Todo list created");
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || "Failed to create todo list");
    },
  });
}

export function useUpdateTodoList(listId: number, projectId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (updates: Partial<CreateTodoListData>) => {
      const { data } = await api.patch<TodoList>(`/todo-lists/${listId}`, updates);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["todoLists", listId] });
      queryClient.invalidateQueries({ queryKey: ["todoLists", projectId] });
      toast.success("Todo list updated");
    },
  });
}

export function useDeleteTodoList(listId: number, projectId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {
      await api.delete(`/todo-lists/${listId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["todoLists", projectId] });
      toast.success("Todo list deleted");
    },
  });
}
