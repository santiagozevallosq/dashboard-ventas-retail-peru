library(shiny)
library(dplyr)
library(ggplot2)
library(scales)

# 1. Cargar la base que esta en la misma carpeta de la aplicacion.
ventas <- read.csv("ventas.csv", stringsAsFactors = FALSE)
ventas$fecha <- as.Date(ventas$fecha)

regiones <- c("Todas", sort(unique(ventas$region)))
canales <- c("Todos", sort(unique(ventas$canal)))
categorias <- c("Todas", sort(unique(ventas$categoria)))

# 2. Interfaz: filtros en una barra lateral, KPIs y graficos en el panel principal.
ui <- fluidPage(
  titlePanel("Dashboard de Ventas - Retail Peru"),
  sidebarLayout(
    sidebarPanel(
      dateRangeInput(
        "fechas", "Rango de fechas",
        start = min(ventas$fecha), end = max(ventas$fecha),
        min = min(ventas$fecha), max = max(ventas$fecha)
      ),
      selectInput("region", "Region", choices = regiones),
      selectInput("canal", "Canal de venta", choices = canales),
      selectInput("categoria", "Categoria", choices = categorias)
    ),
    mainPanel(
      fluidRow(
        column(3, h4("Ventas totales (S/)"), textOutput("kpi_ventas")),
        column(3, h4("Margen total (S/)"), textOutput("kpi_margen")),
        column(3, h4("Transacciones"), textOutput("kpi_transacciones")),
        column(3, h4("Ticket promedio (S/)"), textOutput("kpi_ticket"))
      ),
      tags$hr(),
      fluidRow(
        column(6, plotOutput("grafico_tendencia", height = "280px")),
        column(6, plotOutput("grafico_categoria", height = "280px"))
      ),
      fluidRow(
        column(6, plotOutput("grafico_region", height = "280px")),
        column(6, plotOutput("grafico_medio_pago", height = "280px"))
      ),
      tags$hr(),
      h4("Detalle de transacciones"),
      downloadButton("descargar", "Descargar datos filtrados (CSV)"),
      tags$br(), tags$br(),
      tableOutput("tabla")
    )
  )
)

# 3. Logica del servidor.
server <- function(input, output) {
  datos_filtrados <- reactive({
    datos <- ventas %>%
      filter(fecha >= input$fechas[1], fecha <= input$fechas[2])

    if (input$region != "Todas") datos <- datos %>% filter(region == input$region)
    if (input$canal != "Todos") datos <- datos %>% filter(canal == input$canal)
    if (input$categoria != "Todas") datos <- datos %>% filter(categoria == input$categoria)

    datos
  })

  # KPIs
  output$kpi_ventas <- renderText({
    comma(sum(datos_filtrados()$ventas_soles), accuracy = 1)
  })
  output$kpi_margen <- renderText({
    comma(sum(datos_filtrados()$margen_soles), accuracy = 1)
  })
  output$kpi_transacciones <- renderText({
    comma(nrow(datos_filtrados()))
  })
  output$kpi_ticket <- renderText({
    datos <- datos_filtrados()
    ticket <- if (nrow(datos) > 0) sum(datos$ventas_soles) / nrow(datos) else 0
    comma(ticket, accuracy = 0.1)
  })

  # Graficos
  output$grafico_tendencia <- renderPlot({
    datos <- datos_filtrados() %>%
      mutate(mes = format(fecha, "%Y-%m")) %>%
      group_by(mes) %>%
      summarise(ventas_soles = sum(ventas_soles), .groups = "drop")

    ggplot(datos, aes(x = mes, y = ventas_soles, group = 1)) +
      geom_line(color = "#117A78", linewidth = 1) +
      geom_point(color = "#117A78") +
      labs(title = "Tendencia de ventas en el tiempo", x = "Mes", y = "Ventas (S/)") +
      theme_minimal() +
      theme(axis.text.x = element_text(angle = 45, hjust = 1))
  })

  output$grafico_categoria <- renderPlot({
    datos <- datos_filtrados() %>%
      group_by(categoria) %>%
      summarise(ventas_soles = sum(ventas_soles), .groups = "drop") %>%
      arrange(desc(ventas_soles))

    ggplot(datos, aes(x = reorder(categoria, ventas_soles), y = ventas_soles)) +
      geom_col(fill = "#117A78") +
      coord_flip() +
      labs(title = "Ventas por categoria", x = NULL, y = "Ventas (S/)") +
      theme_minimal()
  })

  output$grafico_region <- renderPlot({
    datos <- datos_filtrados() %>%
      group_by(region) %>%
      summarise(ventas_soles = sum(ventas_soles), .groups = "drop") %>%
      arrange(desc(ventas_soles))

    ggplot(datos, aes(x = reorder(region, ventas_soles), y = ventas_soles)) +
      geom_col(fill = "#F2A104") +
      coord_flip() +
      labs(title = "Ventas por region", x = NULL, y = "Ventas (S/)") +
      theme_minimal()
  })

  output$grafico_medio_pago <- renderPlot({
    datos <- datos_filtrados() %>%
      group_by(medio_pago) %>%
      summarise(ventas_soles = sum(ventas_soles), .groups = "drop") %>%
      arrange(desc(ventas_soles))

    ggplot(datos, aes(x = reorder(medio_pago, ventas_soles), y = ventas_soles)) +
      geom_col(fill = "#8E44AD") +
      coord_flip() +
      labs(title = "Ventas por medio de pago", x = NULL, y = "Ventas (S/)") +
      theme_minimal()
  })

  # Tabla y descarga
  output$tabla <- renderTable({
    datos_filtrados() %>%
      arrange(desc(fecha)) %>%
      head(50)
  })

  output$descargar <- downloadHandler(
    filename = function() "ventas_filtradas.csv",
    content = function(file) {
      write.csv(datos_filtrados(), file, row.names = FALSE)
    }
  )
}

shinyApp(ui = ui, server = server)
