# Test Data

This directory contains sample documents for testing the RAG Document Assistant.

## Available Test Documents

### 1. `sample_ml_document.txt`
**Topic:** Machine Learning Engineering Best Practices

**Content Overview:**
- Data management strategies
- Model development workflows
- Production deployment practices
- MLOps and team collaboration

**Use for testing:**
- Basic Q&A functionality
- Single document summarization
- Citation verification

**Sample Questions:**
```
- What are the best practices for data management in ML?
- How should I monitor ML models in production?
- What are the key components of MLOps?
```

### 2. `sample_rag_guide.txt`
**Topic:** Retrieval-Augmented Generation Systems

**Content Overview:**
- RAG architecture and components
- Implementation strategies
- Best practices and common challenges
- Advanced techniques

**Use for testing:**
- Technical document Q&A
- Complex multi-part questions
- Comparison with ML document

**Sample Questions:**
```
- What is RAG and how does it work?
- What are the common challenges in RAG systems?
- How should I choose a chunking strategy?
- What vector stores are recommended?
```

## Multi-Document Testing

### Comparison Queries
Test the multi-document comparison feature with both documents:

```
- Compare the approaches to monitoring in both documents
- What are the common themes between ML engineering and RAG implementation?
- How do the best practices differ between general ML and RAG systems?
```

### Cross-Document Questions
Test retrieval across multiple documents:

```
- What do both documents say about data quality?
- How is evaluation approached in ML vs RAG systems?
- What are the production considerations mentioned in both documents?
```

## Adding Your Own Test Data

To add custom test documents:

1. **Supported Formats:**
   - `.txt` - Plain text files
   - `.pdf` - PDF documents
   - `.docx` - Microsoft Word documents

2. **Size Limits:**
   - Maximum 10MB per file (configurable in `.env`)

3. **Best Practices:**
   - Use descriptive filenames
   - Include diverse content types
   - Test with both short and long documents
   - Include documents with different structures

## Testing Checklist

Use these documents to verify:

- [ ] Document upload and parsing
- [ ] Text chunking and embedding
- [ ] Vector store persistence
- [ ] Q&A with accurate responses
- [ ] Citation generation
- [ ] Document summarization
- [ ] Multi-document comparison
- [ ] Error handling for unsupported formats
- [ ] Performance with multiple documents

## Performance Benchmarks

Expected performance with test documents:

- **Upload + Processing:** < 5 seconds per document
- **Query Response Time:** < 2 seconds
- **Summary Generation:** < 10 seconds
- **Multi-Doc Comparison:** < 15 seconds

*Note: Times may vary based on API latency and system resources*

## Troubleshooting

**Issue:** Documents not processing
- Check file format is supported
- Verify file is not corrupted
- Check application logs

**Issue:** Poor retrieval quality
- Try adjusting chunk size in config
- Increase number of retrieved chunks (top_k)
- Lower similarity threshold

**Issue:** Slow performance
- Enable caching in configuration
- Use FAISS instead of ChromaDB for speed
- Reduce chunk_size if documents are very large

## License

These test documents are created specifically for this project and are available under the same license as the main application.
