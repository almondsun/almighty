using System.Globalization;
using System.Text.Json;

namespace Expenses;

record Expense(string Description, decimal Amount);

class MainForm : Form
{
    readonly TextBox description = new() { AccessibleName = "Description", PlaceholderText = "Description", Width = 200 };
    readonly TextBox amount = new() { AccessibleName = "Amount", PlaceholderText = "Amount", Width = 100 };
    readonly Button add = new() { Text = "Add", AccessibleName = "Add" };
    readonly ListBox list = new() { AccessibleName = "Expense list", Width = 420, Height = 200 };
    readonly Button delete = new() { Text = "Remove", AccessibleName = "Remove" };
    readonly Label total = new() { AutoSize = true };
    readonly Label status = new() { AutoSize = true, ForeColor = Color.DarkRed };
    readonly List<Expense> items = new();
    static readonly string File = Path.Combine(AppContext.BaseDirectory, "expenses.json");

    public MainForm()
    {
        Text = "Expenses";
        ClientSize = new Size(460, 340);
        var flow = new FlowLayoutPanel { Dock = DockStyle.Fill, Padding = new Padding(10) };
        flow.Controls.AddRange(new Control[] { description, amount, add, list, delete, total, status });
        flow.SetFlowBreak(add, true);
        flow.SetFlowBreak(list, true);
        flow.SetFlowBreak(delete, true);
        flow.SetFlowBreak(total, true);
        Controls.Add(flow);
        add.Click += (_, _) => Add();
        delete.Click += (_, _) => Delete();
        AcceptButton = add;
        Load_();
        Refresh_();
    }

    void Add()
    {
        var d = description.Text.Trim();
        if (d.Length == 0) { status.Text = "Description required"; return; }
        if (!decimal.TryParse(amount.Text.Trim(), NumberStyles.Number, CultureInfo.InvariantCulture, out var a) || a <= 0)
        { status.Text = "Invalid amount"; return; }
        items.Add(new Expense(d, a));
        description.Clear();
        amount.Clear();
        status.Text = "";
        Save();
        Refresh_();
    }

    void Delete()
    {
        if (list.SelectedIndex < 0) return;
        items.RemoveAt(list.SelectedIndex);
        Save();
        Refresh_();
    }

    void Refresh_()
    {
        list.Items.Clear();
        foreach (var e in items) list.Items.Add($"{e.Description}: {e.Amount.ToString("0.00", CultureInfo.InvariantCulture)}");
        total.Text = "Total: " + items.Sum(e => e.Amount).ToString("0.00", CultureInfo.InvariantCulture);
    }

    void Load_()
    {
        if (!System.IO.File.Exists(File)) return;
        try { items.AddRange(JsonSerializer.Deserialize<List<Expense>>(System.IO.File.ReadAllText(File)) ?? new()); }
        catch (JsonException) { }
    }

    void Save() => System.IO.File.WriteAllText(File, JsonSerializer.Serialize(items));
}

static class Program
{
    [STAThread]
    static void Main()
    {
        ApplicationConfiguration.Initialize();
        Application.Run(new MainForm());
    }
}
