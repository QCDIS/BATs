###Functions for IAS SDM BAT 

##Clean species names 
clean_species_name <- function(species_name) {
  name <- gsub(" f\\. ", "_", species_name)
  name <- gsub(" ", "_", name)
  name <- gsub("\\.", "", name)
  return(name)
}

#-----------------------------------------------------------------------------
# GBIF download function
#-----------------------------------------------------------------------------

download_gbif_data <- function(sp_name, max_attempts = 3, path = output_path) {
  cat("\n=========================================\n")
  cat("Processing:", sp_name, "\n")
  cat("=========================================\n")

  GBIF_USER = Sys.getenv("GBIF_USER")
  GBIF_PASSWORD = Sys.getenv("GBIF_PASSWORD")
  GBIF_MAIL = Sys.getenv("GBIF_MAIL")

  if (any(c(GBIF_USER, GBIF_PASSWORD, GBIF_MAIL) == "")){
    stop("GBIF credentials not set in environment variables. Please set GBIF_USER, GBIF_PASSWORD, and GBIF_MAIL.")
  }
  
  for (attempt in 1:max_attempts) {
    tryCatch({
      # Get species key
      backbone <- name_backbone(sp_name)
      sp_key <- backbone$speciesKey
      
      if (is.null(sp_key) || is.na(sp_key)) {
        # Try alternative search
        cat("No species key found, trying genus key...\n")
        sp_key <- backbone$genusKey
        if (is.null(sp_key) || is.na(sp_key)) {
          warning("No valid key found for: ", sp_name)
          return(NULL)
        }
      }
      
      cat("Taxon key:", sp_key, "\n")
      cat("Downloading occurrence data...\n")
      
      # Download occurrence data
      dl <- occ_download(
        pred("taxonKey", sp_key),
        pred("hasCoordinate", TRUE),
        pred("hasGeospatialIssue", FALSE),
        pred("occurrenceStatus", "PRESENT"),
        pred_in("basisOfRecord", c("HUMAN_OBSERVATION", "PRESERVED_SPECIMEN", "MACHINE_OBSERVATION")),
        pred_gte("year", 1980),
        pred_within(europe_bbox),
        format = "SIMPLE_CSV",
        user = GBIF_USER,
        pwd = GBIF_PASSWORD,
        email = GBIF_MAIL
      )
      
      # Wait for download completion
      cat("Waiting for GBIF download to complete...\n")
      
      # Get download status and wait
      dl_status <- occ_download_meta(dl)
      status <- dl_status$status
      start_time <- Sys.time()
      
      while (status != "SUCCEEDED" && status != "FAILED") {
        if (difftime(Sys.time(), start_time, units = "mins") > 60) {
          cat("Download timeout after 60 minutes\n")
          break
        }
        
        Sys.sleep(30)  # Check every 30 seconds
        dl_status <- tryCatch(occ_download_meta(dl), error = function(e) NULL)
        
        if (!is.null(dl_status)) {
          status <- dl_status$status
          cat("  Current status:", status, "\n")
          
          if (status == "SUCCEEDED") {
            cat("  Download succeeded!\n")
            break
          } else if (status == "FAILED") {
            cat("  Download failed\n")
            return(NULL)
          }
        }
      }
      
      if (status != "SUCCEEDED") {
        cat("Download did not succeed. Status:", status, "\n")
        return(NULL)
      }
      
      # Save downloaded data
      dat <- occ_download_get(dl, overwrite = TRUE, path = path) #%>% 
     #   occ_download_import()
      
      cat("Records downloaded:", nrow(dat), "\n")
      
      # Save raw data
     # clean_name <- clean_species_name(sp_name)
     # raw_file <- file.path(raw_output_dir, paste0("GBIF_raw_", clean_name, ".csv"))
    #  fwrite(dat, raw_file)
    #  cat("Raw data saved to:", raw_file, "\n")
      
      return(dat)
      
    }, error = function(e) {
      cat("Attempt", attempt, "failed for", sp_name, ":", e$message, "\n")
      if (attempt == max_attempts) {
        cat("All attempts failed for", sp_name, "\n")
        return(NULL)
      }
      cat("Waiting 30 seconds before retry...\n")
      Sys.sleep(30)  # Wait before retry
    })
  }
  return(NULL)
}




#-----------------------------------------------------------------------------
# Function to clean raw occurrence data
#-----------------------------------------------------------------------------

clean_gbif_data <- function(dat, sp_name) { 
  if (is.null(dat) || nrow(dat) == 0) {
    cat("No data to clean for", sp_name, "\n")
    return(NULL)
  }
  
  cat("Cleaning data for", sp_name, "...\n")
  
  sp_clean <- dat %>%
    # Select relevant columns
    dplyr::select(
      any_of(c(
        "gbifID", "species", "decimalLongitude", "decimalLatitude", 
        "countryCode", "year", "basisOfRecord", "coordinateUncertaintyInMeters",
        "eventDate", "month", "day"
      ))
    ) %>%
    # Ensure coordinate columns exist
    {
      if (!all(c("decimalLongitude", "decimalLatitude") %in% names(.))) {
        cat("Warning: Coordinate columns missing for", sp_name, "\n")
        return(NULL)
      } else .
    } %>%
    # Remove NA coordinates
    filter(!is.na(decimalLongitude) & !is.na(decimalLatitude)) %>%
    # Remove records with high uncertainty (>5km)
    {
      if ("coordinateUncertaintyInMeters" %in% names(.)) {
        filter(., is.na(coordinateUncertaintyInMeters) | coordinateUncertaintyInMeters <= 5000)
      } else .
    } %>%
    # Remove obvious errors of coordinates
    filter(!(decimalLongitude == 0 & decimalLatitude == 0)) %>%
    # Select period
    filter(year >= 1980 | is.na(year)) %>%
    # Remove duplicated coordinates only if in same year
    distinct(decimalLongitude, decimalLatitude, year, .keep_all = TRUE)
  
  cat("After cleaning:", nrow(sp_clean), "records\n")
  
  if (nrow(sp_clean) == 0) {
    return(NULL)
  }
  
  # Final occurrence data structure
  sp_final <- sp_clean %>%
    mutate(
      longitude = decimalLongitude,
      latitude = decimalLatitude
    ) %>%
    dplyr::select(
      any_of(c("gbifID", "species", "longitude", "latitude", "year", 
               "countryCode", "basisOfRecord", "coordinateUncertaintyInMeters",
               "eventDate"))
    ) %>%
    mutate(species = sp_name) %>%
    # Final duplicate check (same location, same year)
    distinct(longitude, latitude, year, .keep_all = TRUE) %>%
    arrange(year)
  
  cat("Final records:", nrow(sp_final), "\n")
  cat("=== CLEANING RESULTS for", sp_name, "===\n")
  cat("Records kept:", nrow(sp_final), "\n")
  cat("( Different year occurrences at same location are KEPT for temporal analysis)\n\n")
  
  return(sp_final)
}


##Function for hyperparameter tuning 
hyperparameter_tuning <- function(train_data) {
  # For large dataset with 50,000+ samples. ---- NOTE: does this apply for also small datasets? does this need to be conditional? 
  tune_grid <- expand.grid(
    mtry = c(4, 6, 8),           # sqrt(17) ≈ 4.12
    ntree = c(500, 1000, 1500),
    nodesize = c(1, 5, 10)
  )
  
  best_auc <- 0
  best_params <- NULL
  
  # Create stratified folds for cross-validation
  #cat("Creating 5-fold stratified cross-validation folds...\n")
  folds <- createFolds(as.factor(train_data$presence), 
                       k = 5,
                       list = TRUE)
  
  #cat("\nTuning progress (", nrow(tune_grid), " combinations):\n", sep="")
  #pb <- txtProgressBar(min = 0, max = nrow(tune_grid), style = 3)
  
  for (i in 1:nrow(tune_grid)) {
    fold_aucs <- numeric(length(folds))
    
    for (fold in 1:length(folds)) {
      val_indices <- folds[[fold]]
      cv_train <- train_data[-val_indices, ]
      cv_val <- train_data[val_indices, ]
      
      # Subsample for faster tuning (maintaining class balance)
      if(nrow(cv_train) > 10000) {
        # Take balanced sample: 2000 from each class
        presence_idx <- which(cv_train$presence == 1)
        background_idx <- which(cv_train$presence == 0)
        
        sample_presence <- sample(presence_idx, min(2000, length(presence_idx)))
        sample_background <- sample(background_idx, min(2000, length(background_idx)))
        
        cv_train_small <- cv_train[c(sample_presence, sample_background), ]
      } else {
        cv_train_small <- cv_train
      }
      
      rf_temp <- randomForest(
        x = cv_train_small[, ..predictors],
        y = as.factor(cv_train_small$presence),
        ntree = tune_grid$ntree[i],
        mtry = tune_grid$mtry[i],
        nodesize = tune_grid$nodesize[i],
        importance = FALSE,
        sampsize = rep(min(1000, min(table(cv_train_small$presence))), 2),
        strata = as.factor(cv_train_small$presence)
      )
      
      pred_prob <- predict(rf_temp, cv_val[, ..predictors], type = "prob")[, "1"]
      roc_temp <- roc(cv_val$presence, pred_prob, quiet = TRUE)
      fold_aucs[fold] <- auc(roc_temp)
    }
    
    mean_auc <- mean(fold_aucs)
  #  setTxtProgressBar(pb, i)
    
    if (mean_auc > best_auc) {
      best_auc <- mean_auc ##do we need mean_auc and best_auc somewhere for the output?
      best_params <- tune_grid[i, ]
    }
  }
  return(best_params)
}


##Random Forest Model:
rf_model <- function(train_data, best_params, balanced_samp_size) {
  randomForest(
  x = train_data[, .(bio02, bio07, bio08, bio09, bio10, 
                     bio15, bio16, bio17,
                     cti, spi, str_slope, str_order, elev_to_outlet,
                     cropland, forest, shrub, grassland, urban, bare)],
  y = as.factor(train_data$presence),
  ntree = ifelse(is.null(best_params$ntree), 1000, best_params$ntree),
  mtry = ifelse(is.null(best_params$mtry), 6, best_params$mtry),
  nodesize = ifelse(is.null(best_params$nodesize), 1, best_params$nodesize),
  importance = TRUE,
  sampsize = rep(balanced_samp_size, 2),  # Balanced sampling
  strata = as.factor(train_data$presence),
  do.trace = 100,
  keep.forest = TRUE
)
}

##Plot of relative importance of predictor variables 
variable_importance_plot <- function(imp_df) {
  for(i in 1:nrow(imp_df)) {
    cat(sprintf("%-15s: %5.1f%%\n", 
                imp_df$FullName[i], 
                imp_df$Pct_Importance[i]))
  }
  
  # Create visualization
  imp_df$FullName <- factor(imp_df$FullName, 
                            levels = imp_df$FullName[order(imp_df$Pct_Importance)])
  
  p_importance <- ggplot(imp_df, aes(x = Pct_Importance, y = FullName)) +
    geom_col(fill = "#2E86AB", width = 0.7) +
    geom_text(aes(label = paste0(round(Pct_Importance, 1), "%")), 
              hjust = -0.1, size = 3, color = "black") +
    labs(x = "Relative importance (%)", 
         y = NULL,
         title = "",
    ) +
    theme_minimal(base_size = 11) +
    theme(
      plot.background = element_rect(fill = "white", color = NA),
      panel.background = element_rect(fill = "white", color = NA),
      plot.title = element_text(size = 12, face = "bold"),
      plot.subtitle = element_text(size = 10),
      axis.text = element_text(color = "black"),
      panel.grid.major.y = element_blank(),
      panel.grid.major.x = element_line(color = "grey80"),
    ) +
    scale_x_continuous(expand = expansion(mult = c(0, 0.12)))
  
  return(p_importance)
}  
  


##Response curves for habitat suitability for each of the predictors 
habitat_suitability_response_curves <- function(train_data, rf_model, predictors) {
  
  # Function to create response curves
  create_response_curve <- function(variable, n_points = 100) {
    # Create baseline data with median values for all predictors
    base_data <- train_data[, lapply(.SD, median), .SDcols = predictors]
    base_data <- base_data[rep(1, n_points)]
    
    # Get range of the variable
    var_range <- seq(min(train_data[[variable]], na.rm = TRUE), 
                     max(train_data[[variable]], na.rm = TRUE), 
                     length.out = n_points)
    base_data[[variable]] <- var_range
    
    # Predict suitability
    predictions <- predict(rf_model, base_data, type = "prob")[, "1"]
    
    return(data.frame(variable = var_range, suitability = predictions))
  }
  
  #cat("\nGenerating response curves for all predictors...\n")
  
  
  response_curves <- list()
  variable_stats <- data.frame()
  
  for(var in predictors) {
    response_curves[[var]] <- create_response_curve(var, n_points = 100)
    
    # Calculate statistics
    curve_data <- response_curves[[var]]
    var_min <- min(curve_data$suitability, na.rm = TRUE)
    var_max <- max(curve_data$suitability, na.rm = TRUE)
    var_range <- var_max - var_min
    var_peak <- curve_data$variable[which.max(curve_data$suitability)]
    peak_suitability <- max(curve_data$suitability, na.rm = TRUE)
    
    # Store statistics
    variable_stats <- rbind(variable_stats, data.frame(
      Variable = var,
      Type = ifelse(var %in% c("bio02", "bio07", "bio08", "bio09", "bio10", 
                               "bio15", "bio16", "bio17"), 
                    "Climate", 
                    ifelse(var %in% c("cti", "spi", "str_slope", "str_order", "elev_to_outlet"),
                           "Hydrology", "Land Cover")),
      Min_Suitability = var_min,
      Max_Suitability = var_max,
      Suitability_Range = var_range,
      Peak_Value = var_peak,
      Peak_Suitability = peak_suitability
    ))
    
    cat(sprintf("  %-15s: Suitability = %.3f to %.3f (range: %.3f)\n",
                var, var_min, var_max, var_range))
  }
  
  # Sort by suitability range (most to least influential)
  variable_stats <- variable_stats[order(-variable_stats$Suitability_Range), ]
  return(response_curves)
}


# Function to create response curve plot for a group of variables
create_group_plots <- function(vars_list, group_name, color_var, fill_var, ncol = 2) {
  plot_list <- list()
  
  # Find global y-axis limit for this group
  group_y_max <- max(sapply(vars_list, function(var) {
    max(response_curves[[var]]$suitability, na.rm = TRUE)
  })) * 1.02
  
  for(i in 1:length(vars_list)) {
    var <- vars_list[i]
    curve_data <- response_curves[[var]]
    
    # Determine column position for y-axis label
    col_position <- ifelse(i %% 2 == 1, "left", "right")
    
    p <- ggplot(curve_data, aes(x = variable, y = suitability)) +
      geom_line(linewidth = 1.2, color = color_var) +
      geom_ribbon(aes(ymin = 0, ymax = suitability), 
                  alpha = 0.2, 
                  fill = fill_var) +
      labs(x = var_labels[var],
           y = ifelse(col_position == "left", "Suitability", "")) +
      ylim(0, group_y_max) +
      theme_minimal(base_size = base_font_size) +
      theme(
        axis.title.x = element_text(size = axis_title_size, color = text_color),
        axis.title.y = element_text(size = axis_title_size, color = text_color),
        axis.text.x = element_text(size = axis_text_size, color = text_color),
        axis.text.y = element_text(size = axis_text_size, color = text_color),
        panel.grid.minor = element_blank(),
        panel.grid.major = element_line(color = "grey90", linewidth = 0.4)
      )
    
    plot_list[[i]] <- p
  }
  
  # Arrange plots in grid
  combined_plot <- gridExtra::grid.arrange(
    grobs = plot_list, 
    ncol = ncol,
    top = grid::textGrob(group_name, 
                         gp = grid::gpar(fontsize = 12, fontface = "bold"))
  )
  
  return(combined_plot)
}


##Function to predict habitat suitability

predict_chunk <- function(data, model, chunk_size = 1000000) {
  n <- nrow(data)
  chunks <- seq(1, n, by = chunk_size)
  all_predictions <- numeric(n)
  
  for (i in seq_along(chunks)) {
    start <- chunks[i]
    end <- min(start + chunk_size - 1, n)
    cat("Processing chunk", i, "of", length(chunks), "\n")
    
    chunk_data <- data[start:end, .(bio02, bio07, bio08, bio09, bio10, 
                                    bio15, bio16, bio17,
                                    cti,
                                    spi,
                                    str_slope,
                                    str_order,
                                    elev_to_outlet,
                                    cropland, 
                                    forest,
                                    shrub,
                                    grassland,
                                    urban,
                                    bare
    )]
    
    # Check for and handle missing values
    if(anyNA(chunk_data)) {
      cat("Warning: Missing values found in chunk", i, "- removing rows with NA\n")
      complete_cases <- complete.cases(chunk_data)
      chunk_data_complete <- chunk_data[complete_cases, ]
      
      if(nrow(chunk_data_complete) > 0) {
        chunk_predictions <- predict(model, chunk_data_complete, type = "prob")[,2]
        all_predictions[start:end][complete_cases] <- chunk_predictions
        all_predictions[start:end][!complete_cases] <- NA  # Set NA for incomplete rows
      } else {
        all_predictions[start:end] <- NA
      }
    } else {
      all_predictions[start:end] <- predict(model, chunk_data, type = "prob")[,2]
    }
  }
  
  return(all_predictions)
}



