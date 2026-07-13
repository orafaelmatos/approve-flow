"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useQueryClient } from "@tanstack/react-query";
import { Plus, Trash2 } from "lucide-react";
import { useFieldArray, useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";
import { requestPriorities, requestTypes } from "@procureflow/shared";

import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { createPurchaseRequest, purchaseRequestKeys, submitPurchaseRequest } from "@/services/purchase-requests";

const requestItemSchema = z.object({
  description: z.string().min(2),
  quantity: z.coerce.number().gt(0),
  unit_price: z.coerce.number().gt(0),
  material_code: z.string().min(3),
});

const requestSchema = z.object({
  request_type: z.enum(requestTypes),
  department: z.string().min(2),
  cost_center: z.string().min(4),
  supplier_name: z.string().min(2),
  currency: z.string().length(3),
  priority: z.enum(requestPriorities),
  justification: z.string().min(8),
  attachment_name: z.string().min(3).default("quote.pdf"),
  items: z.array(requestItemSchema).min(1),
});

type RequestFormValues = z.infer<typeof requestSchema>;

export function RequestForm({
  defaultDepartment,
}: {
  defaultDepartment?: string;
}) {
  const queryClient = useQueryClient();
  const form = useForm<RequestFormValues>({
    resolver: zodResolver(requestSchema),
    defaultValues: {
      request_type: "PR",
      department: defaultDepartment ?? "Operations",
      cost_center: "CC-1001",
      supplier_name: "",
      currency: "USD",
      priority: "medium",
      justification: "",
      attachment_name: "quote.pdf",
      items: [{ description: "", quantity: 1, unit_price: 100, material_code: "" }],
    },
  });
  const items = useFieldArray({
    control: form.control,
    name: "items",
  });

  const submitWithIntent = (intent: "draft" | "submit") =>
    form.handleSubmit(async (values) => {
      const created = await createPurchaseRequest({
        request_type: values.request_type,
        department: values.department,
        cost_center: values.cost_center,
        supplier_name: values.supplier_name,
        currency: values.currency,
        priority: values.priority,
        justification: values.justification,
        items: values.items,
        attachments: [{ name: values.attachment_name, type: "pdf" }],
      });
      if (intent === "submit") {
        await submitPurchaseRequest(created.id);
        toast.success("Request created and submitted for approval.");
      } else {
        toast.success("Draft request created.");
      }
      await queryClient.invalidateQueries({ queryKey: ["purchase-requests"] });
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      form.reset({
        ...values,
        supplier_name: "",
        justification: "",
        items: [{ description: "", quantity: 1, unit_price: 100, material_code: "" }],
      });
    });

  return (
    <Card>
      <CardHeader>
        <CardTitle>Create request</CardTitle>
        <CardDescription>Prepare a draft or submit a new PR/PO directly into the approval pipeline.</CardDescription>
      </CardHeader>
      <form className="space-y-4" onSubmit={(event) => event.preventDefault()}>
        <div className="grid gap-4 md:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="request_type">Type</Label>
            <Select id="request_type" {...form.register("request_type")}>
              {requestTypes.map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </Select>
          </div>
          <div className="space-y-2">
            <Label htmlFor="priority">Priority</Label>
            <Select id="priority" {...form.register("priority")}>
              {requestPriorities.map((priority) => (
                <option key={priority} value={priority}>
                  {priority}
                </option>
              ))}
            </Select>
          </div>
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="department">Department</Label>
            <Input id="department" {...form.register("department")} />
          </div>
          <div className="space-y-2">
            <Label htmlFor="cost_center">Cost center</Label>
            <Input id="cost_center" {...form.register("cost_center")} />
          </div>
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="supplier_name">Supplier</Label>
            <Input id="supplier_name" {...form.register("supplier_name")} />
          </div>
          <div className="space-y-2">
            <Label htmlFor="attachment_name">Simulated attachment</Label>
            <Input id="attachment_name" {...form.register("attachment_name")} />
          </div>
        </div>
        <div className="space-y-2">
          <Label htmlFor="justification">Justification</Label>
          <Textarea id="justification" {...form.register("justification")} />
        </div>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-semibold">Items</p>
              <p className="text-sm text-muted-foreground">Add one or more purchase lines with realistic material data.</p>
            </div>
            <Button
              onClick={() => items.append({ description: "", quantity: 1, unit_price: 100, material_code: "" })}
              size="sm"
              type="button"
              variant="secondary"
            >
              <Plus className="mr-2 h-4 w-4" />
              Add item
            </Button>
          </div>
          {items.fields.map((field, index) => (
            <div className="grid gap-3 rounded-[1.5rem] border border-border/80 p-4" key={field.id}>
              <div className="grid gap-3 md:grid-cols-2">
                <Input placeholder="Description" {...form.register(`items.${index}.description`)} />
                <Input placeholder="Material code" {...form.register(`items.${index}.material_code`)} />
              </div>
              <div className="grid gap-3 md:grid-cols-[1fr_1fr_auto]">
                <Input placeholder="Quantity" step="0.01" type="number" {...form.register(`items.${index}.quantity`)} />
                <Input placeholder="Unit price" step="0.01" type="number" {...form.register(`items.${index}.unit_price`)} />
                <Button
                  className="h-11"
                  disabled={items.fields.length === 1}
                  onClick={() => items.remove(index)}
                  type="button"
                  variant="ghost"
                >
                  <Trash2 className="h-4 w-4" />
                </Button>
              </div>
            </div>
          ))}
        </div>
        {form.formState.errors.root ? <p className="text-sm text-danger">{form.formState.errors.root.message}</p> : null}
        <div className="flex flex-wrap gap-3">
          <Button
            disabled={form.formState.isSubmitting}
            onClick={() => void submitWithIntent("draft")()}
            type="button"
            variant="outline"
          >
            Save draft
          </Button>
          <Button
            disabled={form.formState.isSubmitting}
            onClick={() => void submitWithIntent("submit")()}
            type="button"
          >
            Create and submit
          </Button>
        </div>
      </form>
    </Card>
  );
}
